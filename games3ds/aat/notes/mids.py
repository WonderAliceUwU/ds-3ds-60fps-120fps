"""Pictures in between that do not look like something between their neighbours, after dual.py --draw --tag T.   mids.py T [T ...]
Per tile of 16x16, mean colour outside what the two neighbours have by more than 10 levels. The worst ones are saved as before | between | after."""
import pickle
import sys

import numpy as np
from PIL import Image

for t in sys.argv[1:]:
    o, p = (pickle.load(open(f"out/aat/dual_{t}_{m}.pkl", "rb"))["pics"] for m in ("orig", "patch"))
    keys = {}
    for i, x in enumerate(o):
        keys.setdefault(x.tobytes(), i)
    real = [x.tobytes() in keys for x in p]
    P = np.stack([x.reshape(x.shape[0], -1, 4)[:, :, :3] for x in p]).astype(np.float32)
    n, h, w = len(P), P.shape[1] // 16, P.shape[2] // 16
    T = P[:, :h * 16, :w * 16].reshape(n, h, 16, w, 16, 3).mean((2, 4))
    mid = [i for i in range(1, n - 1) if not real[i]]
    bad = []
    for i in mid:
        lo, hi = np.minimum(T[i - 1], T[i + 1]), np.maximum(T[i - 1], T[i + 1])
        out = np.maximum(lo - T[i], T[i] - hi).max(-1)
        if out.max() > 10:
            bad.append((float(out.max()), int((out > 10).sum()), i))
    bad.sort(reverse=True)
    print(f"{t}: pictures in between {len(mid)}, odd {len(bad)}", [(round(a), b, i) for a, b, i in bad[:5]])
    for a, b, i in bad[:2]:
        im = np.concatenate([P[i - 1], P[i], P[i + 1]], 1).astype(np.uint8)[:, :, ::-1]
        Image.fromarray(im).save(f"out/aat/miss/mid_{t}_{i}.png")
