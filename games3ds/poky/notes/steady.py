"""python steady.py <state> <orig|patch> <first> <every> <count> : words that move by the same small step between snapshots (timers of
a wait). Prints address, value at the first snapshot, step per VBlank. Everything is drawn."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60, rate2x
st, m, a, ev, c = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6])
emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
if m == "patch": p60.apply(emu)
play(emu, f"NONE*{a}"); pg = rate2x.pages(emu); pg = pg[pg < 0x9000000]; S = [rate2x.snap(emu, pg).view(np.int32)]
for _ in range(c - 1): play(emu, f"NONE*{ev}"); S.append(rate2x.snap(emu, pg).view(np.int32))
S = np.array(S); w = np.nonzero((S[1:] != S[:-1]).all(0))[0]; V = S[:, w].astype(np.int64); d = np.diff(V, axis=0)
ok = (np.abs(d) <= 2 * ev).all(0) & (np.abs(d) >= ev // 4).all(0) & (np.abs(d - d[0]) <= 1).all(0)
for i in np.nonzero(ok)[0]: print(f"{int(pg[w[i] >> 10]) + int(w[i] & 1023) * 4:08x} {V[0, i]} step {d[:, i].mean() / ev:+.2f}")
F = V.astype(np.int32).view(np.float32).reshape(V.shape) if False else np.ascontiguousarray(S[:, w]).view(np.float32); D = np.diff(F, axis=0)
with np.errstate(all="ignore"): ok = np.isfinite(D).all(0) & (np.abs(D - D[0]) < 1e-3 * np.abs(D[0])).all(0) & (np.abs(F[0]) < 1e4) & (np.abs(D[0]) > 1e-3)
for i in np.nonzero(ok)[0][:40]: print(f"{int(pg[w[i] >> 10]) + int(w[i] & 1023) * 4:08x} float {F[0, i]:.5g} step {D[:, i].mean() / ev:+.4g}")
sys.stdout.flush(); os._exit(0)
