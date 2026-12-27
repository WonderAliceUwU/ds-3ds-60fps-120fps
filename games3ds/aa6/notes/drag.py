"""Drags with the pen: how far the cursor of an examination goes, original and patch.

    python games3ds/aa6/notes/drag.py STATE       STATE: that cursor on the screen (Examine, pointing at a picture, evidence in 3D)

Drags of 80 pixels at several speeds, x and y. Its place is +0x98 of the object at +0x218 of the one at +0x50 of uInvestigationGUI.
Other places: dual.py with its action D. (Idea and first test: Dual Destinies, games3ds/aa5/notes/drag.py.)"""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import AA6
from series import find

for fps in (30, 120):
    if fps == 30 and os.fork():
        continue
    g = AA6(f"drag{fps}_{os.getpid()}", fps=fps)
    out = []
    g.load(sys.argv[1], fps)
    g.go(10)
    c = g.read(g.read(find(g, "uInvestigationGUI", [])[0] + 0x50) + 0x218) + 0x98
    for n, (dx, dy) in [(n, d) for n in (80, 40, 20, 10) for d in ((80, 0), (-80, 0), (60, 40))]:
        g.write(c, 200.0), g.write(c + 4, 120.0)
        g.go(6)
        a = g.read(c, "f32"), g.read(c + 4, "f32")
        for i in range(n + 1):
            g.touch = (160 - dx // 2 + dx * i // n, 120 - dy // 2 + dy * i // n)
            g.step(None)
        g.touch = None
        g.go(8)
        out.append(f"{80 / n:.0f}px/VB:({g.read(c, 'f32') - a[0]:+.1f},{g.read(c + 4, 'f32') - a[1]:+.1f})")
    print(str(fps).ljust(4), *out, flush=True)
    if fps == 30:
        os._exit(0)
os.wait()
