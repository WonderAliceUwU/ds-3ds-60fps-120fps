"""Counters of a short wait: python count.py <state> "<keys before>" "<key>" <n VBlanks>
Lists words that step by +-1 (or +-k constant) on at least 3 updates of the original in that window, with both series."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60, rate2x
MIN = int(os.environ.get('MIN', 3))     # changes needed
def child(st, a, k, n, m):
    emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    if m == "patch": p60.apply(emu)
    play(emu, a, None, lambda n: False); pg = rate2x.pages(emu); pg = pg[pg < 0x9000000]; s = [rate2x.snap(emu, pg)]
    for i in range(n): play(emu, k + "*1", None, lambda n: False); s.append(rate2x.snap(emu, pg))
    np.savez(f"{OUT}/cnt_{m}.npz", s=np.array(s), pg=pg)
if __name__ == "__main__":
    st, a, k, n = *sys.argv[1:4], int(sys.argv[4])
    if len(sys.argv) > 5: child(st, a, k, n, sys.argv[5]); sys.exit()
    ps = [subprocess.Popen([sys.executable, __file__, st, a, k, str(n), m]) for m in ("orig", "patch")]; [p.wait() for p in ps]
    (O, pg), (P, pp) = ((z["s"], z["pg"]) for z in (np.load(f"{OUT}/cnt_{m}.npz") for m in ("orig", "patch"))); assert (pg == pp).all()
    for ty in ("u1", "f4"):
        sz = int(ty[1]); w = np.nonzero((O.view("u4")[1:] != O.view("u4")[:-1]).sum(0) >= MIN)[0]
        o = O.view("u4")[:, w]; p = P.view("u4")[:, w]; o = np.ascontiguousarray(o).view(ty).astype(np.float64); p = np.ascontiguousarray(p).view(ty).astype(float)
        with np.errstate(all="ignore"): d = np.diff(o, axis=0)
        for i in range(o.shape[1]):
            q = d[:, i]; q = q[q != 0]
            if len(q) >= MIN and np.isfinite(q).all() and np.abs(q - q[0]).max() < 1e-4 * abs(q[0]) and (ty == "f4" and 1e-3 < abs(q[0]) < 1e3 or abs(q[0]) == 1):
                if os.environ.get('FAST') and (p[:, i] == o[:, i]).sum() > 3: continue      # only what runs ahead in the patch
                x = w[i * sz // 4] * 4 + i * sz % 4; f = lambda v: " ".join(f"{z:.4g}" for z in v[:, i])
                print(ty, f"{pg[x >> 12] + (x & 0xFFF):08x}", "|", f(o), "|", f(p))
