"""python cnt2x.py <state> "<keys>" [lo-hi] [step] : integer counters that run at double speed anywhere in a run.
Every <step> VBlanks takes 7 snapshots; a word (s32/u8/u16 low part) that steps by the same +-1 on every VBlank of the patch and on
every second VBlank of the original is listed with the time spans where it was seen counting. env P=1: list all of the patch's."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60, rate2x
def child(st, keys, lo, hi, step, m):
    emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    if m == "patch": p60.apply(emu)
    res = {}; cur = {}; seen = set(p60.cros(emu)); L = p60.layout()
    def each(n):
        if m == "patch":
            b = p60.cros(emu)
            for k in set(b) - seen:
                seen.add(k)
                for x, w in L.get(k, {}).items(): emu.write(b[k] + x, w, 4)
        if not lo <= n < hi: return
        k = n % step
        if k == 0: pg = rate2x.pages(emu); cur["p"] = pg[pg < 0x9000000]; cur["s"] = []
        if k <= 6 and "p" in cur: cur["s"].append(rate2x.snap(emu, cur["p"]).ravel().view(np.int32))
        if k == 6 and "p" in cur:
            s = cur["s"]; w = np.nonzero(s[0] != s[6])[0]; v = np.stack([x[w] for x in s]).astype(np.int64)
            d = np.diff(v, axis=0)
            if m == "patch": ok = (np.abs(d) == 1).all(0) & (d == d[0]).all(0)
            else:
                e, o = d[0::2], d[1::2]
                ok = ((np.abs(e) == 1).all(0) & (e == e[0]).all(0) & (o == 0).all(0)) | ((np.abs(o) == 1).all(0) & (o == o[0]).all(0) & (e == 0).all(0))
            for i in np.nonzero(ok)[0]:
                a = int(cur["p"][w[i] // 1024]) + 4 * int(w[i] % 1024); res.setdefault(a, []).append((n - 6, int(v[0, i]), int(d.sum(0)[i] > 0) * 2 - 1))
            cur.clear()
    play(emu, keys, each, lambda n: DR(n)); np.save(f"{OUT}/cnt2x_{m}.npy", res, allow_pickle=True); os._exit(0)
DR = lambda n: bool(os.environ.get("FULL")) or n < 110 or n % 8 >= 6      # FULL=1: draw all (the original stalls otherwise)
if __name__ == "__main__":
    a = sys.argv[1:] ; lo, hi = map(int, (a[2] if len(a) > 2 else "0-99999").split("-")); step = int(a[3]) if len(a) > 3 else 24
    if len(a) > 4: child(a[0], a[1], lo, hi, step, a[4])
    ps = [subprocess.Popen([sys.executable, __file__, a[0], a[1], f"{lo}-{hi}", str(step), m]) for m in ("orig", "patch")]
    for p in ps: p.wait()
    o, p = (np.load(f"{OUT}/cnt2x_{m}.npy", allow_pickle=True).item() for m in ("orig", "patch"))
    print(len(o), "orig", len(p), "patch")
    f = lambda r: " ".join(f"{n}:{v}{'+' if s > 0 else '-'}" for n, v, s in r[:7])
    for x in sorted(p):
        if x in o or os.environ.get("P"): print(hex(x), "|", f(o.get(x, [])), "|", f(p[x]))
