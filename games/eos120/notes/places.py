"""Opens any place of the game by program and compares the codes with the original there. Run from the repository's root.

    P=".venv/bin/python games/eos120/notes/places.py"
    $P jump l311 d5 ...              states out/eos120/st/x_l311.mln with the codes off (l = ground level, d = dungeon)
    $P sweep l 0 430 [part parts]    every ground level (or d 0 180: dungeons): steps, pictures, widescreen -> out/eos120/sweep_*.jsonl
    $P sum l|d                       the table of the sweep, and a sheet with the wide pictures
    $P speeds STATE "B+LEFT*50 ..."  ARM9 x4, x2, x1, widescreen, and a 60 Hz display

Pictures are compared as sets: is every picture of the original there, pixel by pixel, among those of the codes?
It needs a state T01P01A: standing in a town, codes off."""
import ctypes
import glob
import json
import os
import resource
import subprocess
import sys

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
os.chdir(ROOT)
sys.path.insert(0, "tools")
import bench120 as bench  # noqa: E402
import wm  # noqa: E402
from asm import assemble  # noqa: E402
from wm import M  # noqa: E402

G = wm.Game("eos120")
OUT = "out/eos120"
C120, BOTH = os.environ.get("C120", "games/eos120/codes.txt"), os.environ.get("BOTH", f"{OUT}/both.txt")      # or those of a cheat list
CAVE, REQUEST, STEP = 0x023DF000, 0x02324FA0, 0x0200350C
WALK = "B+LEFT*50 B+UP*40 B+RIGHT*50 B+DOWN*40"
FIGHT = "B+LEFT*40 A*6 _*20 B+UP*40 A*6 _*20 RIGHT*50 X*4 _*20 B*4 _*10 DOWN*50 L+A*6 _*20"


def guard(limit=2 << 30):
    """The core never gives its memory back (wm.py has no close): a long script fills the computer. Stop well before."""
    if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > limit:       # bytes on macOS
        raise SystemExit("too much memory: open each place in a process of its own")


def both():
    if "BOTH" in os.environ:
        return
    open(BOTH, "w").write(open(C120).read() + open("games/eos120wide/codes.txt").read())


def call(m, *calls):
    """(function, arguments...) of the game, once in the next step, through the empty function at 0x02008F84."""
    src = "push {r0-r7,r12,lr}\n"
    for c in calls:
        src += "".join(f"ldr r{i},={a & 0xFFFFFFFF:#x}\n" for i, a in enumerate(c[1:])) + f"ldr r12,={c[0]:#x}\nblx r12\n"
    src += "ldr r0,=0x2008F84\nldr r1,=0xE12FFF1E\nstr r1,[r0]\npop {r0-r7,r12,pc}\n.ltorg\n"
    for a, v in assemble(CAVE, src):
        m.w(a, v)
    m.w(*assemble(0x02008F84, f"b {CAVE:#x}")[0])
    for _ in range(400):
        m.f()
        if m.r(0x02008F84) == 0xE12FFF1E:
            return
    raise SystemExit("call not taken")


def ground(m, level):
    for o, v in ((8, level), (12, 0), (20, 3), (24, 1), (16, 1), (28, 1)):
        m.w(REQUEST + o, v)


def dungeon(m, d):
    call(m, (0x0204B820, 0, 38, d), (0x0204B820, 0, 39, d), (0x0204B820, 0, 41, d), (0x0204E94C, d))
    for o, v in ((24, 1), (16, 1), (28, 3)):
        m.w(REQUEST + o, v)


def in_dungeon(m):
    return m.r(0x0234C1DC) == 0xEBF33F60


def in_ground(m):
    return m.r(0x022E925C) == 0xEBF4699D and m.r(0x02324CC0) != 0


def jump(kind, n, name):
    """Makes the state; tells if a map was loaded."""
    m = M(G, 1, 4, "T01P01A", codes=None, sav="")
    m.f(n=5)
    (ground if kind == "l" else dungeon)(m, n)
    m.f(n=150)
    for _ in range(12):
        m.f(n=30)
        if (in_ground if kind == "l" else in_dungeon)(m):
            m.f(n=90)
            m.save(name)
            return True
    m.save(name)
    return False


def go(st, codes, seq, ref=None, arm=4, wide=0, lead=1, keep=True):
    guard()
    ref = ref or (2 if codes else 1)
    m = M(G, ref, arm, st, codes=codes, sav="")
    if wide:
        m.wide(342, 1)
    m.f(n=8 if ref == 2 else 4 + lead)
    n, p = [0], []
    cb = wm.CALLBACK(lambda pc, regs: n.__setitem__(0, n[0] + 1))
    wm.exec_on(STEP)
    wm.L.wm_cb(ctypes.cast(cb, ctypes.c_void_p))
    for _ in bench.play(m, bench.script(seq)):
        if keep:
            p.append(hash(m.screens().tobytes()))
        wm.events()
    wm.hooks_off()
    return p, n[0], m


def changes(p):
    return [x for i, x in enumerate(p) if i == 0 or x != p[i - 1]]


def wide_picture(m):
    s, t = m.screens(), []
    for i in (0, 1):
        x = np.concatenate([m.side(i)[0], s[i], m.side(i)[1]], 1)
        t.append(np.pad(x, ((0, 0), ((342 - x.shape[1]) // 2,) * 2)))
    return np.concatenate(t, 0).astype("<u4")


def one(kind, i, st):
    r = {"id": i}
    if not jump(kind, i, st):
        return dict(r, map=False), None
    seq = WALK if kind == "l" else FIGHT
    o, n0, m = go(st, None, seq)
    del m
    p, n1, m = go(st, C120, seq)
    del m
    u, s = changes(o), set(p)
    _, n2, m = go(st, BOTH, seq, wide=1, keep=False)
    r.update(map=True, steps=[n0, n1, n2], new=[len(u), len(changes(p))], exact=sum(x in s for x in u),
             wide=bool(m.r(0x04000304) & 0x8000), sky=m.r(0x02324CC0) and kind == "l" and m.r(m.r(0x022F2F04) + 12))
    return r, wide_picture(m)


def sweep(kind, a, b, part=0, parts=1):
    """Each place in a process of its own, for the memory. Two parts at a time are enough for 8 GB."""
    st = f"tmp_{kind}{part}"
    done = {json.loads(x)["id"] for g in glob.glob(f"{OUT}/sweep_{kind}*.jsonl") for x in open(g)}
    for i in list(range(a, b))[part::parts]:
        if i in done:
            continue
        subprocess.run([sys.executable, __file__, "one", kind, str(i), str(part)], timeout=180)
    if os.path.exists(G.state(st)):
        os.remove(G.state(st))


def one_line(kind, i, part):
    r, w = one(kind, i, f"tmp_{kind}{part}")
    if w is not None:
        np.save(f"{OUT}/wide/{kind}{i}.npy", w[::2, ::2])
    with open(f"{OUT}/sweep_{kind}{part}.jsonl", "a") as h:
        h.write(json.dumps(r, default=int) + "\n")


def total(kind):
    from PIL import Image
    q = sorted((json.loads(x) for g in glob.glob(f"{OUT}/sweep_{kind}*.jsonl") for x in open(g)), key=lambda r: r["id"])
    k = [r for r in q if r["map"]]
    print(f"{len(q)} opened, {len(k)} with a map; steps unlike the original's:",
          [(r["id"], r["steps"]) for r in k if max(r["steps"]) - min(r["steps"]) > 1])
    print("pictures of the original", sum(r["new"][0] for r in k), "exact", sum(r["exact"] for r in k), "; pictures of the codes",
          sum(r["new"][1] for r in k), "; places with all of them", sum(r["exact"] == r["new"][0] for r in k))
    print("not all:", [(r["id"], r["exact"], r["new"]) for r in k if r["exact"] < r["new"][0]])
    print("not wide:", [r["id"] for r in k if not r["wide"]], "skies:", {s: [r["id"] for r in k if r["sky"] == s][:6] for s in (1, 2, 3)})
    print("no map:", [r["id"] for r in q if not r["map"]])
    ids = [r["id"] for r in k]
    for n in range(0, len(ids), 48):
        ims = [np.load(f"{OUT}/wide/{kind}{i}.npy")[:96] for i in ids[n:n + 48]]
        ims += [np.zeros_like(ims[0])] * (-len(ims) % 8)
        x = np.concatenate([np.concatenate([np.pad(y, ((0, 4), (0, 4))) for y in ims[j:j + 8]], 1) for j in range(0, len(ims), 8)])
        x = np.stack([(x >> s) & 255 for s in (16, 8, 0)], -1).astype("u1")
        Image.fromarray(x if x.max() > 63 else x * 4).save(f"{OUT}/wide_{kind}_{n // 48}.png")


def speeds(st, seq):
    o, n, m = go(st, None, seq)
    print(st, "original: steps", n, "pictures", len(changes(o)))
    for arm in (4, 2, 1):
        a, na, m = go(st, None, seq, arm=arm)
        u = changes(a)
        p, nb, m = go(st, C120, seq, arm=arm)
        _, nw, m = go(st, BOTH, seq, arm=arm, wide=1, keep=False)
        print(f"  120 Hz, ARM9 x{arm}: steps {nb}, wide {nw} (original {na}); pictures {len(changes(p))}, exact {sum(x in set(p) for x in u)} of {len(u)}")
    for lead in (0, 1):
        p, nb, m = go(st, C120, seq, ref=1, lead=lead)
        if p == o:
            break
    print("  60 Hz display: steps", nb, "every picture as the original's:", p == o)


if __name__ == "__main__":
    os.makedirs(f"{OUT}/wide", exist_ok=True)
    both()
    c, a = sys.argv[1], sys.argv[2:]
    if c == "jump":
        for x in a:
            print(x, "map" if jump(x[0], int(x[1:]), "x_" + x) else "NO map")
    elif c == "sweep":
        sweep(a[0], *map(int, a[1:]))
    elif c == "one":
        one_line(a[0], int(a[1]), int(a[2]))
    elif c == "sum":
        total(a[0])
    elif c == "speeds":
        speeds(*a)
