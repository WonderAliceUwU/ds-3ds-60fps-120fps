"""Where does a script command spend its wait? Steps of the script player (+0x2C8) and its timer (+0x2CC), at 30 and at 120.

    python games3ds/aa6/notes/steps.py COMMAND SCENE [VBLANKS]     SCENE = number of survey.py; needs out/aa6/title.st

Prints, for each time COMMAND is the one waiting, the VBlanks and updates in every step. Steps of a fixed time must last the same."""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
from aa6 import AA6

cmd, n = int(sys.argv[1]), int(sys.argv[2])
vb = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
name = sorted(kinds.commands())[n]
for fps in (30, 120):
    if os.fork():
        os.wait()
        continue
    g = AA6(f"steps{fps}_{n}", fps=fps)
    g.load("out/aa6/title.st", fps)
    g.log_script()
    g.jump(int(name[3:5]), int(name[7:10]), int(name[11:15]))
    rows, last, prev = [], 0, None
    for v in range(vb):
        q = v - last
        g.step("A" if q >= 45 and (q - 45) % 40 < 5 else None)
        if g.events():
            last = v
        p = g.read(g.LOG - 4)
        if not p:
            continue
        now = (g.read(p + 0x264), g.read(p + 0x2C8))
        if now != prev:
            rows.append((v, g.updates(), *now))
            prev = now
    print(fps, name, *[f"step {s}: {b[0] - v} vb {b[1] - u} upd |" for (v, u, c, s), b in zip(rows, rows[1:]) if c == cmd], flush=True)
    os._exit(0)
