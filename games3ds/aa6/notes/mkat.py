"""States of the original inside scenes, for speeds.py, rates.py and dual.py.

    python games3ds/aa6/notes/mkat.py OUTDIR NAME=SCENE:VB | NAME=SCENE:E<command>[+VB] ...   -> OUTDIR/NAME.st, OUTDIR/NAME.png

SCENE = number as in survey.py and places.py. A bot presses A (slowly, as in survey.py, for a VBlank; fast for a command, at most
6000 VBlanks) until that VBlank, or until the script reaches that command and VB more VBlanks pass, or it
stops because the place waits for the player. Needs out/aa6/title.st."""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
from aa6 import AA6

T = sorted(kinds.commands())
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
g = AA6(f"mkat_{os.getpid()}")
g.dir = out
for a in sys.argv[2:]:
    tag, w = a.split("=")
    n, w = w.split(":")
    cmd, _, late = w.partition("+")
    name = T[int(n)]
    g.load("out/aa6/title.st", 30)
    g.log_script()
    g.jump(int(name[3:5]), int(name[7:10]), int(name[11:15]))
    last, end, c = 0, int(w) if w[0] != "E" else 6000, None
    quiet, per = (45, 40) if w[0] != "E" else (12, 14)
    for v in range(6000 + int(late or 0)):
        q = v - last
        g.step("A" if (c is None and v > 60 and q >= quiet and (q - quiet) % per < 5) else None)
        ev = g.events()
        if ev:
            last = v
            if w[0] == "E" and c is None and int(cmd[1:]) in [x[0] for x in ev]:
                c, end = v, v + int(late or 0)
        if v >= end or q > 900:  # nothing for 15 s: a place that waits for something else than A
            break
    ok = w[0] != "E" or c is not None
    g.save_state(f"{out}/{tag}.st")
    g.shot(tag, 8)
    print(tag, name, "command at" if c else "stopped at", c or v, "" if ok else "NOT REACHED: stops at %d" % last, flush=True)
