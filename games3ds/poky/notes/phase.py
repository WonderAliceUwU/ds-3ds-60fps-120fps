"""python phase.py <tag> [step] : where the patch gains or loses time against the original, from the pictures of ab.py.
Dynamic time warping of the top screens: prints original VBlank -> patch VBlank, and their difference, every <step>."""
import os, sys
import numpy as np
OUT = os.path.abspath(__file__ + "/../../../../out/poky")
def path(tag):
    o, p = (np.load(f"{OUT}/ab_{tag}_{m}.npz")["fb"][:, 2:58:3, ::4].astype(np.float32) for m in ("orig", "patch"))
    o, p = o.reshape(len(o), -1), p.reshape(len(p), -1)
    D = np.sqrt(np.maximum((o ** 2).sum(1)[:, None] + (p ** 2).sum(1)[None] - 2 * o @ p.T, 0)) / o.shape[1] ** .5 + .05
    n, m = D.shape; A = np.full((n + 1, m + 1), np.inf); A[0, 0] = 0; B = np.zeros((n, m), np.int8)
    for i in range(n):
        for j in range(m):
            c = (A[i, j], A[i, j + 1] , A[i + 1, j]); k = int(np.argmin(c)); B[i, j] = k; A[i + 1, j + 1] = c[k] + D[i, j]
    i = n - 1; j = int(np.argmin(A[n, 1:] / (n + np.arange(1, m + 1)))) if A[n, m] > 2 * A[n, 1:].min() else m - 1; r = []
    while i >= 0 and j >= 0:
        r.append((i, j, D[i, j])); k = B[i, j]
        if k in (0, 1): i -= 1
        if k in (0, 2): j -= 1
    return r[::-1]
if __name__ == "__main__":
    st = int(sys.argv[2]) if len(sys.argv) > 2 else 20; last = -st
    for i, j, d in path(sys.argv[1]):
        if i >= last + st: last = i; print(f"{i}>{j}({j - i:+d},{d:.0f})", end=" ")
    print()
