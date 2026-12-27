"""Zoom and turn of the 3D evidence while something is held: original, limiter only (zoom left as it was) and patch.

    python games3ds/aa5/notes/zoom.py STATE       STATE: E292 of scene 748 (mkat.py evid=748:E292+400)

Zoom = +0x258 of uInvestigationEvidenceGUI every 6 VBlanks. Turn = the quaternion at +0x50 of the object at +0x88 of uInvestigationGUI's
+0x200 of the same object, as the angle turned so far in degrees."""
import math
import os
import sys

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5
from series import find

HOLD = ("X", "B", "T15,45", "T15,197", "RIGHT", "UP", "D120,120,200,120,42")
RUNS = (("original", 60), ("limiter", 120), ("patch", 120))
for pair in (RUNS[:2], RUNS[2:]):  # two at once at most
    kids = []
    for label, fps in pair:
        p = os.fork()
        if p:
            kids.append(p)
            continue
        g = AA5(f"zoom{label}", fps=fps)
        for h in HOLD:
            g.load(sys.argv[1], fps)
            if label == "limiter":
                for a in (0x3141F8, 0x31422C, 0x314828, 0x31484C):
                    g.write(a, 0xEB000000 | ((0x313FC0 - a - 8) >> 2) & 0xFFFFFF)
            g.go(6)
            o = find(g, "uInvestigationEvidenceGUI", [])[0]
            q = g.read(g.read(o + 0x200) + 0x88) + 0x50
            quat = lambda: [g.read(q + 4 * i, "f32") for i in range(4)]
            z, a, q0 = [], [], quat()

            def look():
                z.append(round(g.read(o + 0x258, "f32"), 1))
                d = abs(sum(x * y for x, y in zip(q0, quat())))
                a.append(round(math.degrees(2 * math.acos(min(1, d))), 1))
            if h[0] == "D":
                g.drag(*map(int, h[1:].split(",")))
                look()
            else:
                g.touch = tuple(map(int, h[1:].split(","))) if h[0] == "T" else None
                for _ in range(7):
                    g.go(6, None if g.touch else h)
                    look()
            print(f"{label:9s}{h:20s} zoom", *z, " turn", *a, flush=True)
        os._exit(0)
    for p in kids:
        os.waitpid(p, 0)
