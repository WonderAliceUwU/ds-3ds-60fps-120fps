"""Follow what a held key moves: floats that move only while KEY is held, at the same VBlanks at 60 and at 120.

    python games3ds/aa5/notes/held.py STATE "SETUP ACTIONS" KEY [N=60] [TOP=12]

KEY may be "+0.5,0": the circle pad (x, y). SETUP as in dual.py (w, T, keys). Prints, for the floats that move most evenly, their distance after N/4, N/2, 3N/4, N VBlanks.
"""
import subprocess
import sys

sys.path.insert(0, "games3ds/aa5/notes")
import numpy as np


def one(st, setup, key, n, fps, out):
    from aa5 import AA5
    from rates import snap
    g = AA5(f"held{fps}", fps=fps)
    g.load(st, float(fps))
    for a in setup.split():
        if a[0] == "w":
            g.go(int(a[1:]))
        else:
            g.touch = tuple(map(int, a[1:].split(","))) if a[0] == "T" else None
            for _ in range(5):
                g.step(None if a[0] == "T" else a)
            g.touch = None
    S = [snap(g)[0x5D4000 - 0x51B000:]]
    for _ in range(6):
        g.step()
    S.append(snap(g)[0x5D4000 - 0x51B000:])
    if key[0] == "+":
        g.stick = tuple(map(float, key[1:].split(",")))
    for i in range(4):
        for _ in range(n // 4):
            g.step(None if g.stick else key)
        S.append(snap(g)[0x5D4000 - 0x51B000:])
    np.save(out, np.stack([s.view(np.float32) for s in S]))


if __name__ == "__main__":
    if sys.argv[1] == "-one":
        one(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), sys.argv[7])
        sys.exit()
    st, setup, key = sys.argv[1:4]
    n = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    top = int(sys.argv[5]) if len(sys.argv) > 5 else 12
    D = []
    for f in ("60", "120"):
        subprocess.run([sys.executable, __file__, "-one", st, setup, key, str(n), f, f"out/aa5/held{f}.npy"], check=True)
        D.append(np.load(f"out/aa5/held{f}.npy", mmap_mode="r"))
    A = np.asarray(D[0])
    with np.errstate(all="ignore"):
        d = np.diff(A, axis=0)
        ok = (A[0] == A[1]) & np.isfinite(A).all(0) & (np.abs(A) < 1e5).all(0) & (np.abs(d[1:]) > 1).all(0)
        ok &= (np.sign(d[2:]) == np.sign(d[1])).all(0)
        ok &= (np.abs(A[1]) > 1e-3) | (A[1] == 0)
    seen = {}
    for i in np.flatnonzero(ok):
        a, b = (tuple(np.round(np.asarray(x[2:, i]) - x[1, i], 1).tolist()) for x in D)
        seen.setdefault((a, b), []).append(int(i))
    for (a, b), l in sorted(seen.items(), key=lambda x: -len(x[1]))[:top]:
        print(f"{len(l)}x {hex(0x08000000 + 4 * l[0])} original {a} 120 {b}")
