"""Words of memory that grow twice as fast with the patch: things that count pictures.   counters.py STATE [STATE ...]
Expected: only 0x360164 and 0x52A21C/220, the display's own counters."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, "games3ds/aa4/notes")
R = [(0x35F000, 0x537000 - 0x35F000), (0x30000000, 0x3880000)]
N = 60


def take(st, mode):
    from aa4 import AA4
    g = AA4(f"cnt_{st}_{mode}", fps=60 if mode == "orig" else 120)
    g.load(f"out/aa4/{st}.st", patch=mode != "orig")
    all_ = lambda: [np.frombuffer(b"".join(g.read_bytes(a + i, min(65536, s - i)) for i in range(0, s, 65536)), "<u4") for a, s in R]
    g.go(30)
    out = all_()
    for _ in range(2):
        g.go(N)
        out += all_()
    np.savez(f"out/aa4/cnt_{st}_{mode}.npz", *out)
    os._exit(0)


def one(st):
    fs = [f"out/aa4/cnt_{st}_{m}.npz" for m in ("orig", "patch")]
    for p in [subprocess.Popen([sys.executable, __file__, "-", st, m], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL) for m in ("orig", "patch")]:
        p.wait()
    o, p = (np.load(f) for f in fs)
    r = []
    for i, (a, s) in enumerate(R):
        d = [[z[f"arr_{i + 2 * j + 2}"].astype(np.int64) - z[f"arr_{i + 2 * j}"] for j in (0, 1)] for z in (o, p)]
        # the same growth in both halves, and double with the patch; whole numbers and floats
        k = (abs(d[0][0]) >= 5) & (abs(d[0][0]) < 1e7) & (abs(d[0][0] - d[0][1]) <= 1) & (abs(d[1][0] - 2 * d[0][0]) <= 3) & (abs(d[1][1] - 2 * d[0][1]) <= 3)
        with np.errstate(all="ignore"):
            f = [[z[f"arr_{i + 2 * j + 2}"].view("<f4").astype(float) - z[f"arr_{i + 2 * j}"].view("<f4") for j in (0, 1)] for z in (o, p)]
            t = abs(f[0][0]) * .05
            q = (abs(f[0][0]) > .01) & (abs(f[0][0]) < 1e5) & (abs(f[0][0] - f[0][1]) < t) & (abs(f[1][0] - 2 * f[0][0]) < t) & (abs(f[1][1] - 2 * f[0][1]) < t)
        r += [(hex(a + 4 * x), int(d[0][0][x]), int(d[1][0][x])) for x in np.nonzero(k)[0]]
        r += [(hex(a + 4 * x), "f", float(f[0][0][x]), float(f[1][0][x])) for x in np.nonzero(q)[0]]
    for f in fs:
        os.remove(f)
    print(st, len(r), r[:14], flush=True)


if sys.argv[1] == "-":
    take(*sys.argv[2:])
with ThreadPoolExecutor(2) as ex:
    list(ex.map(one, sys.argv[1:]))
