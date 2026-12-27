"""Address that handles script command N in the dispatcher 0x245080: follows the code with r1 = N until it leaves the
compare / jump table part.   python games3ds/aa6/notes/handlers.py [-w] 371 85 ..."""
import struct
import sys

import capstone

c = open("out/aa6/code.bin", "rb").read()
B = 0x100000
md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
rd = lambda a: struct.unpack_from("<I", c, a - B)[0]
COND = {"eq": lambda x, y: x == y, "ne": lambda x, y: x != y, "gt": lambda x, y: x > y, "lt": lambda x, y: x < y,
        "ge": lambda x, y: x >= y, "le": lambda x, y: x <= y, "lo": lambda x, y: x % 2**32 < y, "hs": lambda x, y: x % 2**32 >= y,
        "hi": lambda x, y: x % 2**32 > y, "ls": lambda x, y: x % 2**32 <= y}


def handler(n, pc=0x2450CC):
    """pc=0x251038 with r1 = r2 = N: the per-update function 0x251030 of the commands that wait."""
    reg, f = {"r1": n, "r2": n, "r0": n}, (0, 0)
    for _ in range(80):
        i = next(md.disasm(c[pc - B:pc - B + 4], pc))
        m, o = i.mnemonic, i.op_str.replace(" ", "").split(",")
        if (m == "ldr" and o[1] in ("[r4", "[r0")) or m[0] == "v" or m.startswith("str") or (m == "sub" and o[1] == "sp"):
            pc += 4  # the command number is already in r1 / r2; not part of the choice
            continue
        if m == "ldr" and o[1].startswith("[pc") and o[0] != "pc":
            reg[o[0]] = rd(pc + 8 + int(o[2].strip("#]"), 0) if len(o) > 2 else pc + 8)
        elif m == "cmp":
            f = (reg[o[0]], int(o[1][1:], 0) if o[1][0] == "#" else reg[o[1]])
        elif m == "sub":
            reg[o[0]] = reg[o[1]] - (int(o[2][1:], 0) if o[2][0] == "#" else reg[o[2]])
        elif m.startswith("ldr") and o[0] == "pc":
            if COND[m[3:]](*f):
                return rd(pc + 8 + 4 * reg[o[2]])
        elif m[0] == "v" or m == "nop":
            pass
        elif m[0] == "b" and m[1:] in COND:
            if COND[m[1:]](*f):
                pc = int(o[0][1:], 0)
                continue
        elif m == "b":
            pc = int(o[0][1:], 0)
            continue
        else:
            return pc
        pc += 4


if __name__ == "__main__":
    wait = "-w" in sys.argv  # the code that ends the command's wait instead of the one that starts it
    for n in [x for x in sys.argv[1:] if x != "-w"]:
        a = handler(int(n), 0x251038 if wait else 0x2450CC)
        s, p = [], a
        for i in md.disasm(c[a - B:a - B + 40], a):
            s.append(f"{i.mnemonic} {i.op_str}")
            if i.mnemonic in ("b", "bx") or (i.mnemonic == "pop" and "pc" in i.op_str):
                break
        print(n, hex(a), "; ".join(s))
