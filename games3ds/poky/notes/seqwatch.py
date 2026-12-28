"""python seqwatch.py <state> <orig|patch> <VBlanks> [keys] : every SeqSys sequence loaded in the run: when, its length, how its frame
counter (+0x14 of +0x18) moves, and the commands it runs (type, start, end). Everything is drawn."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60
LOG, C1, C2 = 0x00660F80, 0x5A5F00, 0x5A5F40
st, m, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); keys = sys.argv[4] if len(sys.argv) > 4 else "NONE"
emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
if m == "patch": p60.apply(emu)
def put(site, cave, src):
    w = p60.assemble(cave, src)
    for i, x in enumerate(w): emu.write(cave + 4 * i, x, 4)
    emu.write(site, p60.br(0xEB000000, site, cave), 4); return cave + 4 * len(w)
assert put(0x3AD3F4, C1, f"    str r1, [r0, #0xc]\n    ldr ip, ={LOG:#x}\n    str r0, [ip, #4]\n    ldr r2, [ip]\n    add r2, r2, #1\n    str r2, [ip]\n    bx lr\n") <= C2
# command dispatch 0x3AD27C (blx r3; r1 sequence, r2 command: type, start, end): ring of 7 at LOG+16
t = p60.HOOKS["SQDSP"]; go = "bx r3" if m == "orig" else f"b {0x3AD27C + 8 + (((emu.read(0x3AD27C) & 0xFFFFFF) ^ 0x800000) - 0x800000) * 4:#x}"
put(0x3AD27C, C2, f"""
    push  {{r4, r5, r6}}
    ldr   ip, ={LOG:#x}
    ldr   r4, [ip, #8]
    add   r5, r4, #1
    str   r5, [ip, #8]
    cmp   r4, #7
    addlo ip, ip, #16
    addlo ip, ip, r4, lsl #4
    ldmlo r2, {{r4, r5, r6}}
    stmlo ip, {{r1, r4, r5, r6}}
    pop   {{r4, r5, r6}}
    {go}
""")
for i in range(32): emu.write(LOG + 4 * i, 0, 4)
seqs = {}; k0 = [0]
def each(i):
    k = emu.read(LOG)
    if k != k0[0]: k0[0] = k; q = emu.read(LOG + 4); seqs[q] = None; print(f"{i}: load {q:x} length {emu.read(q + 0x18)}", flush=True)
    c = emu.read(LOG + 8)
    for j in range(min(c, 7)):
        s, t, a, b = (emu.read(LOG + 16 + 16 * j + 4 * z) for z in range(4)); print(f"   {i}: seq {s:x} type {t} {a}..{b}")
    if c: emu.write(LOG + 8, 0, 4)
    for q in seqs:
        f = emu.read(q + 0x14), emu.read(q + 0x18)
        if f != seqs[q] and (i % 20 == 0 or seqs[q] is None or f[1] != seqs[q][1]): print(f"   {i}: {q:x} frame {f[0]}/{f[1]}", flush=True)
        seqs[q] = f
play(emu, f"{keys}*{n}" if "*" not in keys else keys, each); sys.stdout.flush(); os._exit(0)
