"""Cursor of an examination dragged with the pen: how far it goes, original, limiter only (part 5 left out) and patch.

    python games3ds/aa5/notes/drag.py STATE       STATE: the cursor on the screen (pointing at a picture, Examine)

Drags of 80 pixels at several speeds; prints how far the cursor went, x and y. Its place is +0x90 of the object at +0x208 of
the uInvestigationPointGUI at +0x50 of uInvestigationGUI."""
import os
import sys

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5
from series import find

D = [(n, d) for n in (80, 40, 27, 16, 10) for d in ((80, 0), (-80, 0), (60, 40))]
for label, fps in (("original", 60), ("limiter", 120), ("patch", 120)):
    if label != "limiter" and os.fork():  # two at once at most
        if label == "patch":
            os.wait()
        continue
    if label == "limiter" and os.fork():
        os.wait(), os.wait()
        continue
    g = AA5(f"drag{label}", fps=fps)
    out = []
    g.load(sys.argv[1], fps)
    if label == "limiter":
        g.write(0x2F3170, 1.5)
    o = g.read(find(g, "uInvestigationGUI", [])[0] + 0x50)
    c = g.read(o + 0x208) + 0x90
    for n, (dx, dy) in D:
        g.write(c, 200.0), g.write(c + 4, 120.0)
        g.go(3)
        a = g.read(c, "f32"), g.read(c + 4, "f32")
        g.drag(160 - dx // 2, 120 - dy // 2, 160 + dx - dx // 2, 120 + dy - dy // 2, n)
        g.go(4)
        out.append(f"{80 / n:.0f}px/VB:({g.read(c, 'f32') - a[0]:+.1f},{g.read(c + 4, 'f32') - a[1]:+.1f})")
    print(label.ljust(9), *out, flush=True)
    os._exit(0)
