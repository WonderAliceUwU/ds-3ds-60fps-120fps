"""Power on, New Game and the first movie to its end: updates a second, picture of the movie, first script commands after it.

    python games3ds/aa5/notes/boot.py FPS [IPS] [LATE] [VB]     LATE = press New Game this many VBlanks later

From New Game on it runs in real time: the movie is read by the host, and at full speed it cannot keep up."""
import os
import sys
import time

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5
from series import find

fps, ips, late, vb = (sys.argv[1:] + ["", "", "", ""])[:4]
late = int(late or 0)
g = AA5(f"boot{fps}_{late}_{os.path.basename(ips)[:4]}", ips or None, fps=fps)
g.draw(False)
ev, rows, u, m = [], [], 0, 0
for v in range(1, int(vb or 9000)):
    t = v - 1200 - late
    if v == 1400:
        t0 = time.time()
    if v > 1400:
        time.sleep(max(0, t0 + (v - 1400) / 60 - time.time()))
    g.step("A" if 0 < t < 6 or 120 < t < 126 else None)
    if v == 100:
        g.hook(), g.log_script()
        u = g.updates()
    elif v > 100:
        ev += [(v, *e) for e in g.events()]
    if v > 1300 and v % 150 == 0:
        n = g.updates()
        if not m or g.read(m) not in vt:
            f = find(g, "uMovie", [])
            m, vt = (f[0], (g.read(f[0]),)) if f else (0, ())
        rows.append((v, round((n - u) / (150 if len(rows) else v - 100) * 60), g.read(m + 0x1D0) if m else None))
        u = n
    if v in (2200, 3500):
        g.shot(f"{v}")
print(fps, late, "(VBlank, updates/s, picture of the movie)", *rows, "real time %.2f" % ((v - 1400) / 60 / (time.time() - t0)), "\n   first commands", ev[:12])
