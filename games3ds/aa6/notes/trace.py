"""Follow the state fields of one object, at 30 and at 120: when does each change?

    python games3ds/aa6/notes/trace.py SCENE VTABLE OFF:TYPE,OFF:TYPE.. [--vb 700] [--from 0] [--clock OFF:TYPE]

VTABLE in hex (first object found with it). Prints a line per change: VBlank, updates, values; --clock is shown but does not
count as a change. The player is the bot of survey.py."""
import argparse
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
from aa6 import AA6
from rates import LO, BSS, addr, snap
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("scene", type=int); ap.add_argument("vt", type=lambda x: int(x, 16)); ap.add_argument("fields")
ap.add_argument("--vb", type=int, default=700); ap.add_argument("--from", dest="lo", type=int, default=0)
ap.add_argument("--clock", default="")
a = ap.parse_args()
F = [(int(x.split(":")[0], 16), x.split(":")[1]) for x in a.fields.split(",")]
K = [(int(x.split(":")[0], 16), x.split(":")[1]) for x in a.clock.split(",") if x]
name = sorted(kinds.commands())[a.scene]
for fps in (30, 120):
    if os.fork():
        os.wait()
        continue
    g = AA6(f"trace{fps}_{os.getpid()}", fps=fps)
    g.load("out/aa6/title.st", fps)
    g.log_script()
    g.jump(int(name[3:5]), int(name[7:10]), int(name[11:15]))
    last, prev, o = 0, None, 0
    for v in range(a.vb):
        q = v - last
        g.step("A" if q >= 45 and (q - 45) % 40 < 5 else None)
        if g.events():
            last = v
        if o and g.read(o) != a.vt:
            print(fps, v, "gone"); o = 0
        if not o and v % 10 == 0:
            w = np.flatnonzero(snap(g) == a.vt)
            w = [addr(int(i)) for i in w if addr(int(i)) >= LO]
            o = w[0] if w else 0
        if o:
            now = [g.read(o + x, t) for x, t in F]
            if now != prev and v >= a.lo:
                print(fps, v, g.updates(), *now, "|", *[round(g.read(o + x, t), 3) for x, t in K])
            prev = now
    sys.stdout.flush()
    os._exit(0)
