"""Movies inside scenes, in real time (the host reads them): updates a second and place of the movie, original and patch.

    python games3ds/aa5/notes/movie.py SCENE,SCENE,... [VB=900]

The place is the time stamp of the picture on show (+0x1C0 of uMovie), in seconds of the movie."""
import os
import sys
import time

sys.path.insert(0, "games3ds/aa5/notes")
import scenes
from aa5 import AA5
from series import find

T = scenes.table()
vb = int(sys.argv[2]) if len(sys.argv) > 2 else 900
for n in map(int, sys.argv[1].split(",")):
    for fps in (60, 120):
        if os.fork():
            continue
        g = AA5(f"movie{fps}", fps=fps)
        g.load("out/aa5/title.st", fps)
        g.log_script()
        g.jump(*T[n][1:4])
        ev, rows, u, m, vt, last = [], [], g.updates(), 0, None, 0
        t0 = time.time()
        for v in range(1, vb + 1):
            time.sleep(max(0, t0 + v / 60 - time.time()))
            q = v - last
            g.step("A" if q >= 45 and (q - 45) % 40 < 5 else None)  # the bot of survey.py
            e = g.events()
            last = v if e else last
            ev += [(v, *x) for x in e if x[0] < 800]
            if v % 60 == 0:
                if not m or g.read(m) != vt:
                    f = find(g, "uMovie", [])
                    m = f[0] if f else 0
                    vt = g.read(m) if m else None
                w = g.updates()
                at = (g.read(m + 0x1C0) + (g.read(m + 0x1C4) << 32)) / 1e6 if m else 0
                rows.append(f"{w - u}@{at:.2f}" if m else f"{w - u}")
                u = w
        print(n, T[n][4], fps, "real time %.2f" % (vb / 60 / (time.time() - t0)), "| updates in each second @ place:", *rows, "| commands", *[f"E{e[1]}@{e[0]}" for e in ev][:20], flush=True)
        os._exit(0)
    os.wait(), os.wait()
