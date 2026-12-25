"""armdis.py <file: code|CroName> <addr> <n>   disassemble. CRO addresses = file offsets.
import: load(name) -> (words, base), find(name, pattern list) with (value, mask) windows."""
import os, sys, struct
import numpy as np
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
ROOT = os.path.abspath(__file__ + "/../../../.."); OUT = ROOT + "/out/poky"
_c = {}
def load(n):
    if n not in _c:
        d = open(OUT + ("/code.bin" if n == "code" else f"/cro/{n}.cro"), "rb").read()
        _c[n] = (np.frombuffer(d[:len(d) & ~3], "<u4"), 0x100000 if n == "code" else 0)
    return _c[n]
md = Cs(CS_ARCH_ARM, CS_MODE_ARM); md.skipdata = True
def dis(n, a, c):
    w, b = load(n); r = []
    for i in md.disasm(w[(a - b) // 4:(a - b) // 4 + c].tobytes(), a):
        s = f"{i.address:08x} {w[(i.address-b)//4]:08x} {i.mnemonic} {i.op_str}"
        if "[pc, #" in i.op_str and i.mnemonic.startswith(("ldr", "vldr")):
            o = i.op_str.split("#")[1].rstrip("]"); t = i.address + 8 + int(o, 0)
            if (t - b) // 4 < len(w):
                v = int(w[(t - b) // 4]); s += f"   ; ={v:#x} {struct.unpack('<f', struct.pack('<I', v))[0]:.6g}"
        r.append(s)
    return "\n".join(r)
def find(n, word, mask=0xFFFFFFFF, lo=0, hi=1 << 32):
    w, b = load(n); i = np.nonzero((w & mask) == word)[0]
    return [int(x) * 4 + b for x in i if lo <= x * 4 + b < hi]
def xref(n, tgt):  # bl/b callers
    w, b = load(n); i = np.arange(len(w), dtype=np.int64)
    off = (w & 0xFFFFFF).astype(np.int64); off = np.where(off & 0x800000, off - (1 << 24), off)
    t = i * 4 + b + 8 + off * 4; m = ((w >> 25) & 7 == 5) & (t == tgt)
    return [int(x) * 4 + b for x in np.nonzero(m)[0]]
if __name__ == "__main__": print(dis(sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 0)))
