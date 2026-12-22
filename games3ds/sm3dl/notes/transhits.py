"""Which state transitions fire (the 0x181454 condition-list walker) during an input script.
A hook at the hit path (0x18149C) stores r5 (walker) and r4 (list node) to scratch 0x431860;
a write watch reports each hit. Side o = original (stock core), k = K=4 (rf core, w11_k4),
2 = K=2 (stock core + build_real.words(2) on w11_r3).
Usage: transhits.py <o|k|2> "<steps>" [from-VBlank]   (steps as in tabreads_steps; side k runs
each VBlank count x2). Prints: VBlank, walker, node, condition vtable, target state."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import sm, patch60
from tabreads_steps import steps

SCR = 0x431860
side, script = sys.argv[1], sys.argv[2]
start = int(sys.argv[3]) if len(sys.argv) > 3 else 0
b = patch60.Builder()
b.hook(0x18149C, f"ldr ip, scr\nstr r5, [ip]\nstr r4, [ip, #4]\nldr r0, [r4, #8]",
       pool=f"scr: .word 0x{SCR:X}")
if side == "k":
    import k4state
    e = k4state.make(os.path.join(sm.STATES, "w11_k4.st"), debug=True); mul = 2
elif side == "2":
    import build_real
    e = sm.make_emu(os.path.join(sm.STATES, "w11_r3.st"), debug=True)
    sm.apply(e, build_real.words(2)); mul = 1
else:
    e = sm.make_emu(os.path.join(sm.STATES, "w11.st"), debug=True); mul = 1
if side != "k" or True:
    pass
sm.apply(e, b.w)
e.watch_add(SCR + 4, 4)
n = 0
script = " ".join(f"{s.rsplit(':', 1)[0]}:{int(s.rsplit(':', 1)[1]) * mul}" for s in script.split())
for k in steps(e, script):
    e.step(k); n += 1
    for kind, sz, v, va, pc, lr in e.watch_hits():
        if n < start * mul:
            continue
        try:
            walker = 0; tr = e.read(v + 8, "s32") & 0xFFFFFFFF
            cond = e.read(tr + 0x10, "s32") & 0xFFFFFFFF; vt = e.read(cond, "s32") & 0xFFFFFFFF; tgt = e.read(tr + 0x14, "s32") & 0xFFFFFFFF
            fn = e.read(vt + 8, "s32") & 0xFFFFFFFF
        except Exception as ex:
            print(n, "unreadable", hex(v), ex); continue
        print(f"{n / mul:6.1f} walker {walker:08X} node {v:08X} cond {cond:08X} vt {vt:08X} fn {fn:06X} -> {tgt:08X}")
