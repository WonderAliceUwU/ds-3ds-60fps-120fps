"""Which parts of the screen move at 120 and which stay at 60: after dual.py ... --draw --tag T.     tiles.py T [T ...]
Per tile of 16x16: changes in the original (n) and in the patch (m). Stuck = moves in the original in an eighth of the steps or more, and m < 1.3 n."""
import pickle
import sys

import numpy as np

for t in sys.argv[1:]:
    C = {}
    for m in ("orig", "patch"):
        L = pickle.load(open(f"out/aat/dual_{t}_{m}.pkl", "rb"))["pics"]
        a = np.stack([x.reshape(x.shape[0], -1, 4) for x in L])
        d = (a[1:] != a[:-1]).any(-1)
        h, w = d.shape[1] // 16, d.shape[2] // 16
        C[m] = d[:, :h * 16, :w * 16].reshape(len(d), h, 16, w, 16).any((2, 4)).sum(0)
    o, p, n = C["orig"], C["patch"], len(a) // 2
    move = o >= n / 8
    stuck = move & (p < 1.3 * o)
    ys, xs = np.nonzero(stuck)
    print(f"{t}: moving tiles {move.sum()}, median gain x{np.median(p[move] / o[move]) if move.any() else 0:.2f}, stuck {stuck.sum()}"
          + (f" (x {xs.min() * 16}-{xs.max() * 16 + 15}, y {ys.min() * 16}-{ys.max() * 16 + 15})" if len(xs) else ""))
    if stuck.any():
        for y in range(o.shape[0]):
            print("  ", "".join("#" if stuck[y, x] else "+" if move[y, x] else "." for x in range(o.shape[1])))
