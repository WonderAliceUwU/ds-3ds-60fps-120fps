"""Watchpoints on the stock Azahar core: watch(emu, addr, size, frames, keys) ->
{(guest code addresses seen after the store in the JIT block, lr): count}. See pagewatch.c.

The guest PC is not known at a fault, but the block's host code ends by loading the guest address it goes
to next (movz/movk immediates): the first code-range constants after the store name the block."""
import ctypes as C, os, struct, subprocess
from collections import Counter
from emu3ds import OUT
class Hit(C.Structure):
    _fields_ = [("addr", C.c_uint64), ("value", C.c_uint64), ("pc", C.c_uint64), ("size", C.c_uint64), ("guest", C.c_uint32 * 16)]
_L = None
def _lib():
    global _L
    if _L is None:
        src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pagewatch.c"); so = os.path.join(OUT, "pagewatch.dylib")
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
            subprocess.run(["clang", "-O2", "-shared", "-o", so, src], check=True)
        _L = C.CDLL(so); _L.pw_watch.argtypes = [C.c_uint64, C.c_uint64]; _L.pw_install()
    return _L
def consts(pc, n=1500, k=3):
    """First k distinct guest code addresses materialised by the host code after pc."""
    w = struct.unpack(f"<{n}I", C.string_at(pc, 4 * n)); reg = {}; out = []
    for x in w:
        if (x & 0x7F800000) == 0x52800000: reg[x & 31] = ((x >> 5) & 0xFFFF) << (16 * ((x >> 21) & 3))
        elif (x & 0x7F800000) == 0x72800000 and (x & 31) in reg:
            s = 16 * ((x >> 21) & 3); reg[x & 31] = reg[x & 31] & ~(0xFFFF << s) | ((x >> 5) & 0xFFFF) << s
        else: continue
        v = reg[x & 31] & 0xFFFFFFFF
        if 0x100000 <= v < 0xA00000 and v & 0xFFFF and v not in out: out.append(v)
        if len(out) >= k: break
    return out
def watch(emu, addr, size=4, frames=20, keys=None, each=None):
    L = _lib(); h = emu.host(addr); L.pw_watch(h, size); res = Counter(); vals = {}; memo = {}
    buf = (Hit * 65536)()
    for f in range(frames):
        L.pw_arm(); emu.step(keys)
        if each: each(f)
        for i in range(L.pw_hits(buf, 65536)):
            x = buf[i]
            if x.pc not in memo: memo[x.pc] = tuple(consts(x.pc))
            k = (memo[x.pc], x.guest[14]); res[k] += 1; vals.setdefault(k, []).append((f, x.value & (1 << 8 * min(x.size, 8)) - 1, tuple(x.guest)))
    L.pw_off()
    return res, vals
