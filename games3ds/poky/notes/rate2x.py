"""What runs twice as fast in the patch: python rate2x.py <state> "<keys before>" [n=24] [types f32,u32,s16]
Snapshots the heap every n VBlanks in both builds (nothing drawn) and lists the addresses whose steady step
per snapshot in the patch is 2x the original's. Known-good things (1x) are only counted."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60
import ctypes as C, time
REG = [(0x08000000, 0x0C000000), (0x14000000, 0x18000000)]
PG = None
def pages(emu):
    """Mapped pages of REG, from the emulator's page table; fixed at the first snapshot (same list in both builds)."""
    emu.host(0x100000); t = np.ctypeslib.as_array(C.cast(emu._pt, C.POINTER(C.c_uint64)), (1 << 20,))
    return np.array([a for lo, hi in REG for a in range(lo, hi, 0x1000) if t[a >> 12]])
def snap(emu, pg):
    t = np.ctypeslib.as_array(C.cast(emu._pt, C.POINTER(C.c_uint64)), (1 << 20,)); out = np.zeros((len(pg), 0x1000), np.uint8)
    for i, a in enumerate(pg.tolist()): C.memmove(out[i].ctypes.data, int(t[a >> 12]), 0x1000)
    return out.reshape(-1)
def child(st, keys, n, mode):
    emu = new(f"ab_{mode}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    if mode == "patch": p60.apply(emu)
    play(emu, keys, None, lambda n: False); last = keys.split(",")[-1].split("*")[0]; s = []; pg = pages(emu)
    for i in range(5):
        play(emu, f"{last}*{n}", None, lambda n: False); s.append(snap(emu, pg))
    np.save(f"{OUT}/r2x_{mode}.npy", np.array(s)); np.save(f"{OUT}/r2x_{mode}_pg.npy", pg)
if __name__ == "__main__":
    st, keys = sys.argv[1:3]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 24
    if len(sys.argv) > 4: child(st, keys, n, sys.argv[4]); sys.exit()
    ps = [subprocess.Popen([sys.executable, __file__, st, keys, str(n), m]) for m in ("orig", "patch")]
    [p.wait() for p in ps]
    O, P = (np.load(f"{OUT}/r2x_{m}.npy", mmap_mode="r") for m in ("orig", "patch"))
    pg, pp = (np.load(f"{OUT}/r2x_{m}_pg.npy") for m in ("orig", "patch"))
    if len(pg) != len(pp) or (pg != pp).any():
        both = np.intersect1d(pg, pp); print("pages differ", len(pg), len(pp)); f = lambda X, g: np.array(X).reshape(5, -1, 0x1000)[:, np.isin(g, both)].reshape(5, -1)
        O, P, pg = f(O, pg), f(P, pp), both
    ad = lambda i, sz: pg[i * sz >> 12] + (i * sz & 0xFFF)
    print("pages", len(pg), "%x..%x" % (pg[0], pg[-1]))
    O, P = np.array(O), np.array(P); w = [(X.view("u4")[1:] != X.view("u4")[:-1]).sum(0) >= 2 for X in (O, P)]
    W = np.nonzero(w[0] & w[1])[0]; O, P = (np.ascontiguousarray(X.view("u4")[:, W]).view("u1") for X in (O, P))   # changing words only
    ad = lambda i, sz: pg[W[i * sz // 4] * 4 >> 12] + (int(W[i * sz // 4]) * 4 & 0xFFF) + i * sz % 4
    for ty in ("f4", "i4", "i2", "u1"):
        o, p = np.array(O).view("<" + ty).astype(np.float64 if ty != "f4" else np.float32), np.array(P).view("<" + ty).astype(np.float64 if ty != "f4" else np.float32)
        with np.errstate(all="ignore"):
            do, dp = np.diff(o, axis=0), np.diff(p, axis=0); so, sp = np.median(do, 0), np.median(dp, 0)
            eq = lambda d, m: (np.abs(d - m) <= np.abs(m) * 1e-3 + 1e-9).sum(0) >= 3
            big = np.abs(so) < 1e4 if ty == "f4" else np.abs(so) <= 8 * n
            ok = eq(do, so) & eq(dp, sp) & (so != 0) & np.isfinite(so) & np.isfinite(sp) & big & (np.abs(so) > 1e-5)
            two = ok & (np.abs(sp / so - 2) < .02); one = ok & (np.abs(sp / so - 1) < .02)
        sz = int(ty[1]); print(ty, "same speed", one.sum(), "double", two.sum())
        if os.environ.get("ONE"):
            for i in np.nonzero(one)[0][:40]: print(f"   = {ad(i, sz):08x} {so[i] / n:.5g} value {o[-1, i]:.6g}")
        for i in np.nonzero(two)[0][:int(os.environ.get('TOP', 40))]: print(f"   {ad(i, sz):08x} step/VBlank orig {so[i] / n:.5g} value {o[-1, i]:.6g}")
