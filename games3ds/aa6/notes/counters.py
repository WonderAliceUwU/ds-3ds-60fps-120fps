"""Countdowns in updates: every "load, subtract 1, store" of the code is made to report the value it had, while a scene runs.

    python games3ds/aa6/notes/counters.py SCENE,SCENE,... [VBLANKS=900] [MAX=30]

SCENE = survey.py's number. A wait of N updates shows as a site whose largest value is N: right only if N is about 0-2 or the
site is not a clock (list sizes, reference counts). Prints site, field, times run, largest value, scenes.
"""
import os
import re
import struct
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import capstone


import kinds
from aa6 import AA6, CAVE, asm

B, END = 0x100000, 0x5DB0C4


def sites():
    c = open("out/aa6/code.bin", "rb").read()
    md = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)
    md.skipdata = True
    I = [(i.address, i.mnemonic, i.op_str) for i in md.disasm(c[:END - B], B)]
    out = []
    for k, (a, m, o) in enumerate(I):
        x = o.split(", ")
        if m != "sub" or len(x) != 3 or x[2] != "#1" or a < 0x17A000:
            continue
        d, s = x[:2]
        ld = None
        for j in range(k - 1, max(0, k - 10), -1):
            if I[j][1].startswith("ldr") and I[j][2].startswith(s + ", ["):
                ld = I[j]
                break
            if I[j][2].startswith(s + ","):
                break
        if not ld or "sp" in ld[2] or s != d:
            continue
        mem = ld[2].split(", ", 1)[1]
        for j in range(k + 1, min(len(I), k + 10)):
            if I[j][1].startswith("str") and I[j][2] == f"{d}, {mem}":
                out.append((a, int(s[1:]) if s[1:].isdigit() else 99, mem, m))
                break
    return [x for x in out if x[1] < 4]


COM = 0x5DB0C8  # one routine per register r0..r3, then 4 words per site: push, bl, b back, count << 16 | largest value


def common(r):
    return f"""mrs ip, cpsr
str lr, [sp, #-4]
ldr r3, [sp, #{4 * r}]
sub r2, r3, #1
str r2, [sp, #{4 * r}]
ldr r0, [lr, #4]
add r0, r0, #0x10000
lsl r1, r0, #16
lsr r1, r1, #16
cmp r3, r1
bls 1f
cmp r3, #0x10000
bhs 1f
sub r0, r0, r1
orr r0, r0, r3
1:
str r0, [lr, #4]
msr cpsr_f, ip
pop {{r0-r3, ip, lr}}
ldr pc, [sp, #-28]
"""


if __name__ == "__main__":
    S = sites()
    names = sorted(kinds.commands())
    vb = int(sys.argv[2]) if len(sys.argv) > 2 else 900
    g = AA6("counters%d" % os.getpid())
    rows = {}
    b = lambda a, t, l=0: 0xEA000000 | l << 24 | ((t - a - 8) >> 2) & 0xFFFFFF
    size = 4 * len(asm.assemble(COM, common(0)))
    first = COM + 4 * size
    room = (CAVE - first) // 16
    parts = [S[i:i + room] for i in range(0, len(S), room)]
    print(len(S), "sites in", len(parts), "passes", flush=True)
    for n in map(int, sys.argv[1].split(",")):
        nm = names[n]
        for part in parts:
            g.load("out/aa6/title.st", 30.0)
            for r in range(4):
                for a, w in asm.assemble(COM + r * size, common(r)):
                    g.write(a, w)
            for k, (a, r, mem, m) in enumerate(part):
                p = first + 16 * k
                for j, w in enumerate((0xE92D500F, b(p + 4, COM + r * size, 1), b(p + 8, a + 4), 0)):
                    g.write(p + 4 * j, w)
                g.write(a, b(a, p))
            g.jump(int(nm[3:5]), int(nm[7:10]), int(nm[11:15]))
            for v in range(vb):
                g.step("A" if v > 150 and v % 60 < 5 else None)
            for k, (a, r, mem, m) in enumerate(part):
                w = g.read(first + 16 * k + 12)
                if w:
                    c, top, sc = rows.get(a, (0, 0, []))
                    rows[a] = (c + (w >> 16), max(top, w & 0xFFFF), sc + [n])
        print("scene", n, nm, len(rows), "sites seen", flush=True)
    F = {x[0]: x for x in S}
    for a, (c, top, sc) in sorted(rows.items(), key=lambda x: -x[1][1]):
        print(hex(a), F[a][2], "times", c, "largest", top, "scenes", *sc[:8])
