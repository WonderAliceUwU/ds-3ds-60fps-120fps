"""Disassemble with literals, strings, callers.   disa.py f ADDR   (whole function)  | disa.py r ADDR N | disa.py c ADDR (callers, words)"""
import bisect
import collections
import re
import struct
import sys

import capstone

D = open("out/pl/code.bin", "rb").read()
B, TEXT = 0x100000, 0x229A88
W = struct.unpack("<%dI" % (len(D) // 4), D)
MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
CALLS, JUMPS = collections.defaultdict(list), collections.defaultdict(list)
for _i, _x in enumerate(W[:TEXT // 4]):
    if _x >> 28 != 15 and _x >> 25 & 7 == 5:
        _o = _x & 0xFFFFFF
        _o -= (_o & 0x800000) << 1
        (CALLS if _x >> 24 & 1 else JUMPS)[B + 4 * (_i + 2 + _o)].append(B + 4 * _i)
PUSH = [B + 4 * i for i, x in enumerate(W[:TEXT // 4]) if x & 0xFFFF4000 == 0xE92D4000]
STARTS = sorted(set(PUSH) | {a for a in CALLS if B <= a < B + TEXT})


def word(a):
    return W[(a - B) // 4]


def s_at(a):
    if B + TEXT <= a < B + len(D):
        m = re.match(rb"[\x20-\x7e]{4,60}\0", D[a - B:a - B + 64])
        if m:
            return repr(m[0][:-1].decode())


def func(a):
    return STARTS[bisect.bisect_right(STARTS, a) - 1]


def line(a):
    x = word(a)
    i = next(MD.disasm(struct.pack("<I", x), a), None)
    if not i:
        return f"{a:x}: .word {x:#x}"
    t = f"{a:x}: {i.mnemonic} {i.op_str}"
    m = re.search(r"\[pc(?:, #(-?)(0x[0-9a-f]+|\d+))?\]", i.op_str)
    if m:
        p = a + 8 + (int(m[2], 0) * (-1 if m[1] else 1) if m[2] else 0)
        if B <= p < B + len(D) - 3:
            v = word(p)
            f = struct.unpack("<f", struct.pack("<I", v))[0]
            t += f"   ; ={v:#x}" + (f" {f:g}" if 1e-6 < abs(f) < 1e7 else "") + (" " + s_at(v) if s_at(v) else "")
    m = re.match(r"(add|sub) \w+, pc, #(0x[0-9a-f]+|\d+)$", f"{i.mnemonic} {i.op_str}")
    if m:
        v = a + 8 + int(m[2], 0) * (1 if m[1] == "add" else -1)
        s = re.match(rb"[\x20-\x7e]{3,60}\0", D[v - B:v - B + 64])
        t += f"   ; ={v:#x}" + (f" {s[0][:-1].decode()!r}" if s else "")
    return t


def end(a):
    k = bisect.bisect_right(STARTS, a)
    return min(STARTS[k] if k < len(STARTS) else B + TEXT, a + 0x3000)


def adrs():
    """{target: [places]} of every ADR of .text"""
    out = collections.defaultdict(list)
    for i, x in enumerate(W[:TEXT // 4]):
        if x & 0x0FFF0000 in (0x028F0000, 0x024F0000):
            r = (x >> 8 & 15) * 2
            v = x & 0xFF
            v = (v >> r | v << (32 - r)) & 0xFFFFFFFF if r else v
            out[B + 4 * i + 8 + (v if x & 0x00800000 else -v)].append(B + 4 * i)
    return out


def callers(a):
    c = [("bl", x) for x in CALLS.get(a, [])] + [("b", x) for x in JUMPS.get(a, []) if func(x) != func(a)]
    c += [("word", B + 4 * i) for i, x in enumerate(W) if x == a]
    return c


if __name__ == "__main__":
    a = int(sys.argv[2], 16)
    if sys.argv[1] == "f":
        print("callers:", " ".join(f"{k} {x:x}({func(x):x})" for k, x in callers(a)[:20]))
        for p in range(a, end(a), 4):
            print(line(p))
    elif sys.argv[1] == "r":
        for p in range(a, a + 4 * int(sys.argv[3]), 4):
            print(line(p))
    else:
        print(" ".join(f"{k} {x:x}({func(x):x})" for k, x in callers(a)))
