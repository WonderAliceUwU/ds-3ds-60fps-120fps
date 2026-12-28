"""python seqlog.py <state> "<keys>" [draw a-b] : when each SeqSys sequence is loaded and ends, original and patch (frame counters
of the live sequence objects), without looking at pictures. Uses a small log cave on SeqSys Load."""
import os, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from drive import *
import p60
LOG = 0x00660F80                 # count, then nothing: the pointer of the last loaded sequence
def child(st, keys, lo, hi, m):
    emu = new(f"ab_{m}"); emu.run(1); emu.load_state(f"{ST}/{st}.st")
    if m == "patch": p60.apply(emu)
    # log cave: replaces `str r1,[r0,#0xc]` at 0x3AD3F4 (after SQD's hook site), keeps it
    c = 0x5A5FC0
    w = p60.assemble(c, f"    str r1, [r0, #0xc]\n    ldr ip, ={LOG:#x}\n    str r0, [ip, #4]\n    ldr r2, [ip]\n    add r2, r2, #1\n    str r2, [ip]\n    bx lr\n")
    assert c + 4 * len(w) <= 0x5A6000
    for i, x in enumerate(w): emu.write(c + 4 * i, x, 4)
    emu.write(0x3AD3F4, p60.br(0xEB000000, 0x3AD3F4, c), 4)
    last = [0, 0]; out = []; loops = []; seen = set(p60.cros(emu)); L = p60.layout()
    def each(n):
        if m == "patch":
            b = p60.cros(emu)
            for k in set(b) - seen:
                seen.add(k)
                for x, w in L.get(k, {}).items(): emu.write(b[k] + x, w, 4)
        k = emu.read(LOG)
        if k != last[0]: last[0] = k; q = emu.read(LOG + 4); out.append((n, emu.read(q + 0x18, "s32")))
        if n % 100 == 99: loops.append(emu.read(0x8C61A78 + 0x24))
    play(emu, keys, each, lambda n: lo <= n < hi or n % 8 >= 6)
    print(m, " ".join(f"{n}:{l}" for n, l in out), flush=True); os._exit(0)
if __name__ == "__main__":
    a = sys.argv[1:]
    d = a[2] if len(a) > 2 else "0-0"
    if len(a) > 3: child(a[0], a[1], *map(int, d.split("-")), a[3])
    ps = [subprocess.Popen([sys.executable, __file__, a[0], a[1], d, m]) for m in ("orig", "patch")]
    for p in ps: p.wait()
