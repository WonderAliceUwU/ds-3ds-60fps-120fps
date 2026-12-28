"""Disassemble code.bin or a CRO file.   dis.py <hexaddr> <n> [file.cro]  (CRO: file offsets)"""
import sys, os
from capstone import *
ROOT = os.path.abspath(__file__ + "/../../../..")
a, n = int(sys.argv[1], 16), int(sys.argv[2])
f = sys.argv[3] if len(sys.argv) > 3 else None
d = open(ROOT + ("/out/um/cro/" + f if f else "/out/um/code.bin"), "rb").read()
b = 0 if f else 0x100000
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
for i in range(n):
    o = a - b + 4 * i
    w = d[o:o + 4]
    x = next(md.disasm(w, a + 4 * i), None)
    s = f"{x.mnemonic} {x.op_str}" if x else ".word"
    if x and "[pc" in x.op_str:
        try:
            k = int(x.op_str.split("#")[1].rstrip("]"), 16); v = d[o + 8 + k:o + 12 + k]; s += "   ; =" + v[::-1].hex()
        except Exception: pass
    print(f"{a+4*i:08x} {w[::-1].hex()} {s}")
