"""Pace of a movie: which new picture of the upper screen appears at which refresh, original and patch.   movie.py STATE STEPS"""
import os
import pickle
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/aa4/notes")
st, n = sys.argv[1], int(sys.argv[2])


def run(mode):
    from aa4 import AA4
    g = AA4(f"mv_{st}_{mode}", fps=60 if mode == "orig" else 120)
    g.load(f"out/aa4/{st}.st", patch=mode != "orig")
    g.draw(True)
    seen, last, tick = [], None, [0]

    def each():
        d, w, h, p = g.fb
        a = np.frombuffer(d, np.uint8).reshape(h, p)[8:232:8, 32:w * 4 - 32:32].astype(np.int16)
        seen.append(a.copy())
    g.each = each
    g.go(n)
    pickle.dump(np.stack(seen), open(f"out/aa4/movie_{st}_{mode}.pkl", "wb"))
    os._exit(0)


if len(sys.argv) > 3:
    run(sys.argv[3])
ps = [subprocess.Popen([sys.executable, __file__, st, str(n), m], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) for m in ("orig", "patch")]
[p.wait() for p in ps]
o, p = (pickle.load(open(f"out/aa4/movie_{st}_{m}.pkl", "rb")) for m in ("orig", "patch"))
ch = lambda a: np.nonzero((np.abs(a[1:] - a[:-1]).mean((1, 2)) > 0.5))[0] + 1
co, cp = ch(o), ch(p)
print(f"new pictures: original {len(co)} in {len(o) / 60:.2f} s, patch {len(cp)} in {len(p) / 120:.2f} s")
lag = []
for i in co[::max(1, len(co) // 24)]:
    e = np.abs(p - o[i]).mean((1, 2))
    j = int(e.argmin())
    if e[j] < 3:
        lag.append((int(i), round(j / 2 - i, 1)))
print("refresh of the original, how much later the same picture is in the patch (refreshes of 1/60 s):", lag)
