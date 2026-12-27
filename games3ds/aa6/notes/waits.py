"""Which script command is waiting, and in which step, along a state continued at 30 and at 120: where the time goes.

    python games3ds/aa6/notes/waits.py STATE "w60 X w120" """
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import AA6

st, acts = sys.argv[1:3]
for fps in (30, 120):
    if os.fork():
        os.wait()
        continue
    g = AA6(f"waits{fps}_{os.getpid()}", fps=fps)
    g.load(st, fps)
    g.hook(g.SLOT)
    g.log_script()
    v, rows, prev = 0, [], None
    for a in acts.split():
        for _ in range(int(a[1:]) if a[0] == "w" and a[1:].isdigit() else 5):
            g.step(a if a[0] != "w" else None)
            v += 1
            for e in g.events():
                rows.append(f"[{v} E{e[0]}]")
            p = g.read(g.LOG - 4)
            now = (g.read(p + 0x264), g.read(p + 0x2C8)) if p else None
            if now != prev:
                rows.append(f"{v}:{now[0]}/{now[1]}" if now else f"{v}:-")
                prev = now
    print(fps, *rows, flush=True)
    os._exit(0)
