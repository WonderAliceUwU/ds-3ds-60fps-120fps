"""Log the arguments of code.bin functions: python args.py <state> "<keys>" <addr,addr,...>
Each entry is replaced by a branch to a cave that stores r0-r3, lr, 4 stack words (last 8 calls) and goes on."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
from p60 import assemble
CAVE, LOG = 0x005A5F00, 0x00660F80        # the end of the second gap: free with the patch in too
def put(emu, addrs):
    at = CAVE
    for k, a in enumerate(addrs):
        src = f"""
    push  {{r4, r5, r6}}
    ldr   r4, ={LOG}
    ldr   r5, [r4]
    add   r6, r5, #1
    str   r6, [r4]
    cmp   r5, #2
    movhi r5, #2
    add   r4, r4, #4
    add   r4, r4, r5, lsl #5
    add   r4, r4, r5, lsl #3
    ldr   r6, ={a}
    stmia r4!, {{r0, r1, r2, r3, r6, lr}}
    ldr   r5, [sp, #12]
    ldr   r6, [sp, #16]
    stmia r4!, {{r5, r6}}
    ldr   r5, [sp, #20]
    ldr   r6, [sp, #24]
    stmia r4!, {{r5, r6}}
    pop   {{r4, r5, r6}}
    .word {emu.read(a):#x}
    b     {a + 4:#x}
    .pool
"""
        w = assemble(at, src)
        for i, x in enumerate(w): emu.write(at + 4 * i, x, 4)
        emu.write(a, 0xEA000000 | (at - a - 8) >> 2 & 0xFFFFFF, 4); at += 4 * len(w)
    assert at <= 0x5A6000
def show(emu):
    n = emu.read(LOG); print("calls", n)
    for i in range(min(n, 3)):
        v = [emu.read(LOG + 4 + 40 * i + 4 * j) for j in range(10)]; print(hex(v[4]), "lr", hex(v[5]), "r0-3", [hex(x) for x in v[:4]], "stack", [hex(x) for x in v[6:]])
if __name__ == "__main__":
    st, keys, ad = sys.argv[1:4]; emu = new("ab_x"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    for i in range(32): emu.write(LOG + 4 * i, 0, 4)
    put(emu, [int(a, 16) for a in ad.split(",")]); play(emu, keys, None, lambda n: False); show(emu)
