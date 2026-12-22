"""Mario-table entries read while a level loads (copied into objects: runtime edits miss them).
loadreads.py <state> "<steps>"  (original game; e.g. w1map "w:200 RIGHT:40 w:60 A:10 w:200 w:200 w:300")"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(__file__))
import sm
from tabreads_steps import steps
import real60
e = sm.make_emu(os.path.join(sm.STATES, sys.argv[1] + ".st"), debug=True)
e.watch_add(0x3EFAB8, 0x548, reads=True)
seen = {}
for k in steps(e, sys.argv[2]):
    e.step(k)
    for kind, sz, v, va, pc, lr in e.watch_hits():
        if kind == "R":
            seen.setdefault(va, set()).add(lr)
done = set(real60.VEL) | set(real60.ACC) | set(real60.SQRT) | set(real60.LAUNCH) | {a for a, _ in real60.INTMUL}
code = open(sm.CODE, "rb").read()
for a in sorted(seen):
    w = struct.unpack_from("<I", code, a - 0x100000)[0]
    f = struct.unpack("<f", struct.pack("<I", w))[0]
    val = w if w < 0x10000 else round(f, 4)
    print("%X %10s %s %s" % (a, val, "scaled" if a in done else "-", " ".join(hex(x) for x in sorted(seen[a])[:4])))
