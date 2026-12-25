"""Spider-Man: Battle for New York, original against the 120 fps codes, in WideMelon 120's core on the computer.

    HOST=<host binary> .venv/bin/python games/bfny120/notes/measure.py <command> ...

    states  [mission ...]             make the states used by the rest (0-21, all by default) from power-on
    pics    <speeds> [mission ...]    different pictures and steps a second, original at ARM9 x1, codes at each speed (e.g. 421)
    whole   [mission ...]             whole pictures equal to the original's, halfway ones between their neighbours
    same    <mission> <step> <speeds> memory at the same step, word by word
    soak    <speed> <secs> [mission ...]  random buttons and pause: steps, longest stop, original | codes
    delay   [mission]                 ms from a press to the first changed pixel
    menus   <second> ...              power-on, intro, title, slots: is there a halfway picture when two whole ones differ?
    sound   <mission> <secs>          silences and loudness

HOST is widemelon-120/tools/host built (with the JIT, without profiling) with host_steps.diff of this folder. Two
emulators at once at most. States and frames go to out/bfny120/.

The buttons go by step, not by time: a small cave in the last bytes of the heap reads them from a table, counts the
steps at CNT and can stop the game at one, so that every version gets the same input. The states are made with the
heap ending where the codes end it (HEAP): a state made with the full heap must NOT be used, the game fills it with
animations in half a minute of fighting and overwrites the caves."""
import glob
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

ROM = os.path.join(ROOT, "roms", "Spider-Man Battle for New York.nds")
CODES = os.path.join(ROOT, "games", "bfny120", "codes.txt")
OUT = os.path.join(ROOT, "out", "bfny120")
CNT = 0x023DFB00
HEAP = 0x023CC000
FRAME = [("t", "<f8"), ("k", "<u4"), ("s", "<u4", (2, 192, 256))]
ORIG = (None, "1", "1")


def run(tag, secs, state=None, keys="", codes=None, r="1", x="1", draw=True, **opts):
    cmd = [os.environ["HOST"], ROM, "--secs", str(secs), "--out", os.path.join(OUT, tag)]
    for name, v in dict(opts, keys=keys, codes=codes, state_in=state and os.path.join(OUT, state)).items():
        if v:
            cmd += ["--" + name.replace("_", "-"), str(v)]
    env = dict(os.environ, REFRESH=r, ARM9X=x, GA=f"{CNT:X}")
    if not draw:
        env["NULL3D"] = "1"
    q = subprocess.run(cmd, env=env, capture_output=True, text=True)
    return q.stdout


def with_keys(tag, script, codes=None, stop=None):
    """script: (step, mask, steps) list. Masks: 1 A, 2 B, 8 START, 10 right, 20 left, 40 up, 80 down, 400 X, 800 Y"""
    pts = sorted({0} | {a for a, _, _ in script} | {a + n for a, _, n in script})
    tab = []
    for t in pts:
        m = 0
        for a, mask, n in script:
            if a <= t < a + n:
                m |= mask
        tab.append((t, m))
    assert len(tab) < 310
    cave = f"""push {{r0-r5}}
 ldr r4,=0x{CNT:X}
 ldr r1,[r4]
 ldr r2,={stop or 0x7fffffff}
 cmp r1,r2
 bhs 9f
 ldr r3,=0x{CNT + 0x100:X}
1: ldr r5,[r3],#4
 mov r0,r5,lsr #16
 cmp r0,r1
 movls r2,r5
 bls 1b
 mvn r2,r2
 mov r0,r2,lsl #22
 mov r0,r0,lsr #22
 strh r0,[r4,#4]
 and r0,r2,#0x2C00
 strh r0,[r4,#6]
 add r1,r1,#1
 str r1,[r4]
 pop {{r0-r5}}
 ldr r12,=0x0208E64C
 bx r12
9: mrs r1,cpsr
 orr r1,r1,#0x80
 msr cpsr_c,r1
8: b 8b
 .ltorg"""
    w = assemble(CNT + 0x10, cave)
    w += [(CNT + 0x100 + 4 * i, t << 16 | m) for i, (t, m) in enumerate(tab)] + [(CNT + 0x100 + 4 * len(tab), 0xFFFF0000)]
    w += assemble(0x02000DB0, f"bl 0x{CNT + 0x10:X}") + [(0x0208E614, CNT + 4), (0x0208E618, CNT + 6)]
    path = os.path.join(OUT, tag + ".codes")
    with open(path, "w") as f:
        f.write((open(codes).read() if codes else "") + "\n" + "\n".join("%08X %08X" % q for q in w) + "\n")
    return path


def buttons(seed, n, pause=False):
    r, k, t = random.Random(seed), [], 10
    while t < n:
        d, m = r.choice([0x10] * 5 + [0x20, 0x40, 0x80, 0x50, 0x60]), r.randint(20, 120)
        k.append((t, d, m))
        t += m
    t = 30
    while t < n:
        m = r.choice([5, 6, 12, 40])
        k.append((t, r.choice([2] * 4 + [1] * 4 + [0x800, 0x200, 0x100, 0x400]), m))
        t += m + r.randint(4, 36)
    return k + ([(t, 8, 6) for t in (700, 760, 1500, 1560)] if pause else [])


def state(n):
    return f"m{n}.state"


def make_state(n):
    keys = "8:8:.2,12:1:.2,16:8:.2," + ",".join(f"{t}:1:.15" for t in range(20, 42))
    path = os.path.join(OUT, f"mk{n}.codes")
    with open(path, "w") as f:
        f.write(f"52028E44 023E0000\n02028E44 {HEAP:08X}\nD2000000 00000000\n"
                f"521614F4 00000000\n021614F4 {int(n):08X}\nD2000000 00000000\n")
    run(f"mk{n}", 50, None, keys, path, x="4", draw=False, state_out=os.path.join(OUT, state(n)))
    return n, "made"


def frames(n, how, secs=(.9, 1.9)):
    codes, r, x = how
    tag = f"p{n}_{bool(codes)}{x}"
    raw = os.path.join(OUT, tag + ".raw")
    t = run(tag, secs[1] + .05, state(n), codes=with_keys(tag, buttons(300 + int(n), 200), codes), r=r, x=x,
            raw=raw, raw0=secs[0], raw1=secs[1], watch=f"{CNT:X}")
    d = np.fromfile(raw, FRAME)
    os.remove(raw)
    w = [q.split() for q in t.splitlines() if q.startswith("W ")]
    return d, (int(w[-1][3]) - int(w[0][3])) / float(w[-1][1])


def pics(speeds, n):
    out = []
    for how in [ORIG] + [(CODES, "0", x) for x in speeds]:
        d, steps = frames(n, how)
        p = d["s"][:, 0]
        out.append(f"{(p[1:] != p[:-1]).any((1, 2)).sum() / (d['t'][-1] - d['t'][0]):.0f} ({steps:.1f})")
    return (n, *out)


def whole(n):
    split = lambda d: np.stack([d["s"][:, 0] >> k & 255 for k in (16, 8, 0)], -1).astype("i2")
    o, p = split(frames(n, ORIG)[0]), split(frames(n, (CODES, "0", "4"))[0])
    near = lambda f: min(int((f != g).any(-1).sum()) for g in o)
    par = min((0, 1), key=lambda q: sum(near(f) for f in p[q::2][6:14]))
    w = [near(f) for f in p[par::2][3:-3]]
    dist = lambda a, b: float(np.abs(a - b).mean())
    h = [(dist(p[i - 1], p[i]), dist(p[i], p[i + 1]), dist(p[i - 1], p[i + 1])) for i in range(par + 1, len(p) - 1, 2)]
    return (n, f"whole equal {w.count(0)}/{len(w)} median {int(np.median(w))} worst {max(w)}",
            f"halfway out of range {sum(c > .05 and max(a, b) > 1.02 * c for a, b, c in h)}/{len(h)}")


def memory(n, step, how):
    codes, r, x = how
    tag, t = f"s{n}_{step}_{bool(codes)}{x}", step / 59.8 + 1.5 + 2 * (x == "1")
    run(tag, t + .05, state(n), codes=with_keys(tag, buttons(300 + int(n), step + 20), codes, step), r=r, x=x, draw=False,
        dump=f"{t:.4f}")
    f, = glob.glob(os.path.join(OUT, tag + "_*.ram"))
    a = np.fromfile(f, "<u4")
    os.remove(f)
    assert a[CNT - 0x02000000 >> 2] == step, "the step was not reached"
    return a[:HEAP - 0x02000000 >> 2]


def same(pool, n, step, speeds):
    """Bones that the game computes while it sends the 3D are one step ahead: the original one step later counts too."""
    hows = [(step, (None, "1", "4")), (step + 1, (None, "1", "4")), (step, (None, "1", "2"))]
    hows += [(step, (CODES, "0", x)) for x in speeds]
    o, later, *rest = pool.map(lambda j: memory(n, *j), hows)
    for (_, how), a in zip(hows[2:], rest):
        d = (a != o) & (a != later)
        d[:0xF0000 // 4] = False
        yield ("codes" if how[0] else "original", "x" + how[2], f"{d.sum()} words differ, {d[0x17A700 // 4:].sum()} in the heap",
               *("%08X" % (0x02000000 + 4 * i) for i in np.nonzero(d)[0][:6]))


def soak(n, x, secs):
    out = [n]
    for codes, r in ((None, "1"), (CODES, "0")):
        tag = f"k{n}_{bool(codes)}{x}"
        t = run(tag, secs, state(n), codes=with_keys(tag, buttons(900 + int(n), int(secs * 60), True), codes), r=r, x=x,
                draw=False, watch=f"{CNT:X}")
        w = [q.split() for q in t.splitlines() if q.startswith("W ")]
        a = np.array([(float(q[1]), int(q[3])) for i, q in enumerate(w) if i == 0 or q[3] != w[i - 1][3]])
        g = np.diff(a[:, 0])
        out.append(f"{int(a[-1, 1])} steps, the last at {a[-1, 0]:.2f}, longest stop {g.max():.2f} s at step {int(a[g.argmax(), 1])}")
    return out


def delay(n, how):
    codes, r, x = how

    def pics_after(mask, phase):
        tag, t0 = f"d{bool(codes)}{x}{mask}{phase}", 2 + phase * .01672 / 4
        raw = os.path.join(OUT, tag + ".raw")
        run(tag, 2.2, state(n), f"{t0:.5f}:{mask}:.1" if mask else "", codes, r, x, raw=raw, raw0=1.99, raw1=2.15)
        d = np.fromfile(raw, FRAME)
        os.remove(raw)
        return d, t0
    still, out = pics_after("", 0)[0], []
    for name, mask in ("A", "1"), ("B", "2"), ("right", "10"):
        ms = []
        for phase in range(4):
            d, t0 = pics_after(mask, phase)
            k = min(len(d), len(still))
            c = np.nonzero((d["s"][:k, 0] != still["s"][:k, 0]).any((1, 2)))[0]
            ms.append((d["t"][c[0]] - t0) * 1000 if len(c) else np.nan)
        out.append(f"{name} {np.mean(ms):.1f}")
    return ("codes" if codes else "original", "x" + x, *out)


def menus(t0, how):
    codes, r, x = how
    keys = "8:8:.2,12:1:.2,16:8:.2,17.8:80:.1,18.3:40:.1,20:1:.2,21.5:80:.1,22:40:.1,24:1:.2,28:1:.2,32:1:.2"
    tag = f"n{t0}{bool(codes)}"
    raw, out = os.path.join(OUT, tag + ".raw"), []
    run(tag, t0 + 4.03, None, keys, codes, r, x, raw=raw, raw0=t0, raw1=t0 + 4)
    d = np.memmap(raw, FRAME, "r")
    for sc in 0, 1:
        p = d["s"][:, sc]
        ne = [bool((p[i] != p[i - 1]).any()) for i in range(1, len(p))]
        text = f"{sum(ne)} changes in 4 s"
        if codes:
            best = max(((sum(ne[i - 1] and ne[i] for i in q), len(q)) for q in (
                [i for i in range(s + 1, len(p) - 1, 2) if (p[i - 1] != p[i + 1]).any()] for s in (0, 1))))
            text += f", halfway picture in {best[0]} of {best[1]}"
        out.append(text)
    os.remove(raw)
    return (t0, "codes" if codes else "original", *out)


def sound(n, secs, how):
    codes, r, x = how
    tag = f"w{bool(codes)}{x}"
    wav = os.path.join(OUT, tag + ".pcm")
    run(tag, secs, state(n), codes=with_keys(tag, buttons(5, int(secs * 60)), codes), r=r, x=x, draw=False, wav=wav)
    a = np.fromfile(wav, "<i2").reshape(-1, 2).astype(float)
    os.remove(wav)
    hz = len(a) / secs
    flat = np.diff(np.nonzero(np.concatenate([[1], np.abs(np.diff(a, axis=0)).sum(1) > 0, [1]]))[0]).max() / hz * 1000
    return ("codes" if codes else "original", f"longest silence {flat:.1f} ms, loudness each second",
            [int(a[int(i * hz):int((i + 1) * hz)].std()) for i in range(int(secs))])


def main():
    os.makedirs(OUT, exist_ok=True)
    cmd, a = sys.argv[1], sys.argv[2:]
    every = [str(i) for i in range(22)]
    new = [(CODES, "0", x) for x in "421"]
    with ThreadPoolExecutor(2) as pool:
        if cmd == "states":
            rows = pool.map(make_state, a or every)
        elif cmd == "pics":
            rows = pool.map(lambda n: pics(a[0], n), a[1:] or every)
        elif cmd == "whole":
            rows = pool.map(whole, a or every)
        elif cmd == "same":
            rows = same(pool, a[0], int(a[1]), a[2])
        elif cmd == "soak":
            rows = pool.map(lambda n: soak(n, a[0], float(a[1])), a[2:] or every)
        elif cmd == "delay":
            rows = pool.map(lambda h: delay((a or ["0"])[0], h), [ORIG, (None, "1", "4")] + new)
        elif cmd == "menus":
            rows = pool.map(lambda j: menus(*j), [(float(t), h) for t in a for h in (ORIG, new[0])])
        elif cmd == "sound":
            rows = pool.map(lambda h: sound(a[0], float(a[1]), h), [ORIG, new[0]])
        else:
            raise SystemExit(__doc__)
        for r in rows:
            print(*r, sep="  ", flush=True)


if __name__ == "__main__":
    main()
