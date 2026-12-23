"""Special-move cutscene (Event3D) at 60 and 120 Hz from the same state: animation frame counters, the cutscene camera's
one, and new top pictures.

    IE_HZ120=1 IE_INTERP120=1 .venv/bin/python games3ds/ie123/notes/ev120.py <state> <n60> [--game 2] [--save DIR[,DIR]]
        [--cpu PCT] [--tag T]    (state: rf core, saved when the animation has just begun)

Ideal: S pictures have the 60 Hz run's counter of that update, L pictures half a step before it."""
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import even120 as E  # noqa: E402
A = {"1": (0x86098C0, 0x86099A0, 0x8609B80), "2": (0x8566188, 0x8566268, 0x8566468)}


def child(st, n, m, g, out):
    from ie import make_emu
    e = make_emu(st)
    for a, v in E.words(g).items():
        if e.host(a):
            e.write(a, v, 4)
    for x in filter(None, os.environ.get("EV_ORIG", "").split(",")):       # put these sites back: which hook does it?
        e.write(*(int(y, 16) for y in x.split(":")), 4)
    R = lambda a, t="u32": e.read(a, t) if a and e.host(a) else 0  # noqa: E731
    rows, top = [], []
    for _ in range(n * m):
        e.step(None)
        am, cam, dl = A[g]
        t = R(R(am) + 0xC)
        fr = [R(R(t + 0x1C * i + 0x10) + 0x910 + 0x24, "s32") if R(t + 0x1C * i + 0x10) else 0 for i in range(min(R(R(am) + 4), 8))]
        fr += [0] * (8 - len(fr)) + [R(R(cam) + 0x1D0, "s32")]
        rows.append([min(R(dl), 99), R(0x42FFAC, "s32"), R(0x42F5A0)] + fr)
        d, w, h, p = e.fb
        top.append(np.frombuffer(d, np.uint8).reshape(h, p)[:h // 2, :w * 4].reshape(h // 2, w, 4)[:, :, :3].copy())
    np.savez(out, rows=np.array(rows), top=np.stack(top))


def report(tag):
    a, b = (np.load(os.path.join(E.DIR, f"ev_{tag}_{m}.npz")) for m in (1, 2))
    ra, rb = a["rows"], b["rows"]
    print("delta 60 ", "".join(str(min(x, 9)) for x in ra[:, 0]))
    print("delta 120", "".join(str(min(x, 9)) for x in rb[:, 0]))
    for n, z in (("60", a), ("120", b)):
        t = z["top"]
        new = [E.changed(x, y) for x, y in zip(t, t[1:])]
        print(f"new top pictures at {n}: {sum(new)}/{len(new)}", "".join(".#"[int(x)] for x in new))
    ta, tb = np.cumsum(ra[:, 0]), np.cumsum(rb[:, 0])
    at = {int(t): i for i, t in reversed(list(enumerate(ta)))}
    for c in range(3, ra.shape[1]):
        if len(set(ra[:, c])) < 3:
            continue
        off, seen = [], 0
        for f in range(4, len(rb)):
            k = at.get(int(tb[f]), 0)
            if k < 1:
                continue
            seen += 1
            p, q = ra[k - 1, c], ra[k, c]
            half = rb[f, 0] == 1 and rb[f, 1] == -1 and 0 < q - p < 0x4000
            want = q - (q - p) // 2 if half else q
            if abs(rb[f, c] - want) > 1:
                off.append((f, int(rb[f, 0]), int(rb[f, c] - want), int(q - p)))
        print("camera" if c == 11 else f"anim {c - 3}", f"{seen} pictures, {len(off)} off", off[:5])


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    g, st, n, tag = opt("--game", "1"), a[0], int(a[1]), opt("--tag", "x")
    if "--child" in a:
        m = int(opt("--child"))
        return child(st, n, m, g, os.path.join(E.DIR, f"ev_{tag}_{m}.npz"))
    E.words(g)
    sv = (opt("--save", "modtest/save")).split(",")
    ps = []
    for i, m in enumerate((1, 2)):
        env = dict(os.environ, EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=str(m), IE_SAVEDIR=sv[i % len(sv)],
                   BENCH_CPU=opt("--cpu", "") if m == 2 else "")
        ps.append(subprocess.Popen([sys.executable, __file__] + a + ["--child", str(m)], env=env))
    if any(p.wait() for p in ps):
        sys.exit("a run failed")
    report(tag)


if __name__ == "__main__":
    main()
