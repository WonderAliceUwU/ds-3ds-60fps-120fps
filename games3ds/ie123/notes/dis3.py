"""Disassemble a mapped game CRO of the bench dumps.   dis3.py <1|2|3> <addr> <words> [before]
Literals and branch targets are shown; `lit <game> <value>` lists the pc-relative loads of a literal value,
`to <game> <addr>` the branches to an address."""
import sys
from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
from port3 import BASE, words

if __name__ == "__main__":
    if sys.argv[1] in ("lit", "to"):
        g, v = int(sys.argv[2]), int(sys.argv[3], 16)
        W, B = words(g), BASE[g]
        for i, x in enumerate(W):
            a = B + 4 * i
            if sys.argv[1] == "to":
                if (x >> 25) & 7 == 5 and x >> 28 != 15 and (a + 8 + 4 * ((x & 0xFFFFFF) - ((x & 0x800000) << 1))) == v:
                    print(f"{a:08X} {x:08X}")
            elif (x & 0x0F7F0000) == 0x051F0000:
                o = x & 0xFFF
                j = (a + 8 + (o if x & 0x800000 else -o) - B) // 4
                if 0 <= j < len(W) and W[j] == v:
                    print(f"{a:08X} literal at {B + 4 * j:08X}")
        sys.exit()
    g, a, n = int(sys.argv[1]), int(sys.argv[2], 16), int(sys.argv[3])
    if len(sys.argv) > 4:
        a -= 4 * int(sys.argv[4])
    W, B = words(g), BASE[g]
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    for i in range(n):
        x = W[(a - B) // 4 + i]
        t = next((f"{m.mnemonic} {m.op_str}" for m in md.disasm(x.to_bytes(4, "little"), a + 4 * i)), ".word")
        if (x & 0x0F7F0000) == 0x051F0000:
            o = x & 0xFFF
            j = (a + 4 * i + 8 + (o if x & 0x800000 else -o) - B) // 4
            t += f"   ; ={W[j]:#x}"
        print(f"{a + 4 * i:08X} {x:08X}  {t}")
