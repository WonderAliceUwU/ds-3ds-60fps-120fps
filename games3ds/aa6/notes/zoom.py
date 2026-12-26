"""Zoom of the 3D evidence: the fingerprint screen is turned into the plain examination (mode byte +0x621 of uInvestigationGUI) and
each key is held: the zoom (+0x2ac of uInvestigationEvidenceGUI) every 6 VBlanks, at 30 and 120.

    python games3ds/aa6/notes/zoom.py STATE [KEYS=X,Y,L] [real]     real = the state is in a real examination (command E292), change nothing"""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import AA6
from series import find

for fps in (30, 120):
    if os.fork():
        continue
    g = AA6(f"zoom{fps}", fps=fps)
    for key in (sys.argv[2] if len(sys.argv) > 2 else "X,Y,L").split(","):
        g.load(sys.argv[1], fps)
        g.go(10)
        o = find(g, "uInvestigationEvidenceGUI", [])[0]
        if "real" not in sys.argv:
            g.write(g.read(o + 0x210) + 0x621, 0, 1)
        z = []
        for _ in range(7):
            g.touch = tuple(map(int, key[1:].split('/'))) if key[0] == 'T' else None
            g.go(6, key if key[0] != 'T' else None)
            z.append((round(g.read(o + 0x2AC, "f32"), 2), g.read(o + 0x1C, "f32").__round__(3)))
        print(fps, key, *z, flush=True)
    os._exit(0)
for _ in range(2):
    os.wait()
