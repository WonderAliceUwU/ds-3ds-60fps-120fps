"""Disassemble whole functions of code.bin, compactly.   fn.py <hexaddr> [...]   (stops at the end by control flow)"""
import sys, os, re
from capstone import *
ROOT = os.path.abspath(__file__ + "/../../../..")
d = open(ROOT + "/out/um/code.bin", "rb").read()
md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
def w(a): return int.from_bytes(d[a - 0x100000:a - 0x100000 + 4], "little")
for s in sys.argv[1:]:
    a = st = int(s, 16); end = a
    print(f"--- {a:06x}")
    while a - st < 0x1800:
        x = next(md.disasm(d[a - 0x100000:a - 0xFFFFC], a), None)
        if not x: print(f"{a:06x} .word {w(a):08x}"); a += 4; continue
        t = f"{x.mnemonic} {x.op_str}"
        m = re.search(r"\[pc, #(-?0x[0-9a-f]+|\d+)\]", x.op_str) or (re.search(r"\[pc\]", x.op_str))
        if m: t += f" ;={w(a + 8 + (int(m.group(1), 0) if m.groups() else 0)):08x}"
        if x.mnemonic[0] == "b" and x.op_str.startswith("#") and x.mnemonic[:2] != "bl" or x.mnemonic in ("blo", "bls", "blt", "ble"):
            tgt = int(x.op_str[1:], 16)
            if st < tgt < st + 0x1800 and not (x.mnemonic == "b" and tgt > a + 0x800): end = max(end, tgt)
        print(f"{a:06x} {t}")
        stop = x.mnemonic in ("b", "bx") or (x.mnemonic in ("pop", "ldm") and "pc" in x.op_str)
        a += 4
        if stop and a > end: break
