"""Every word of a range that changes, VBlank by VBlank: python diffs.py <state> "<keys before>" "<key>" <n> <lo> <hi> [orig|patch]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60, struct
st, a, k, n, lo, hi = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5], 16), int(sys.argv[6], 16)
emu = new("ab_x"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
if sys.argv[7:] == ["patch"]: p60.apply(emu)
play(emu, a, None, lambda n: False); rd = lambda: struct.unpack(f"<{(hi - lo) // 4}I", emu.read_bytes(lo, hi - lo)); p = rd()
for i in range(n):
    play(emu, k + "*1", None, lambda n: False); q = rd()
    f = lambda v: f"{struct.unpack('<f', struct.pack('<I', v))[0]:.4g}" if 0x30000000 < (v & 0x7FFFFFFF) < 0x50000000 else f"{v:x}"
    d = [f"{lo + 4 * j:x}:{f(p[j])}>{f(q[j])}" for j in range(len(p)) if p[j] != q[j]]
    if d: print(i, len(d), " ".join(d[:28]))
    p = q
