"""Screen shake: how often it moves and for how long, original, patch without its part 3, and patch.

    python games3ds/aa5/notes/quake.py STATE TYPE [LENGTH=60]     LENGTH in 1/30 s"""
import os
import sys

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5

st, ty = sys.argv[1], int(sys.argv[2])
length = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
for label, fps in (("original", 60), ("only the limiter", 121), ("patch", 120)):
    if os.fork():
        os.wait()
        continue
    g = AA5(f"quake{label[0]}{ty}", fps=min(fps, 120))
    g.load(st, fps)  # 121: at 120 too, but without the IPS
    if fps == 121:
        g.write(g.read(0x57AE38) + 0x30, 120.0)
    gui = g.read(0x57B508)
    q = g.read(gui + 0x1C8)
    for o, v in ((0x48, 0.0), (0x4C, length), (0x58, 0), (0x5C, 0), (0x60, 0), (0x64, 0)):
        g.write(q + o, v)
    g.write(q + 0x45, ty, 1)
    g.write(q + 0x30, 0, 1)
    seen, m, v = {}, 0, 0

    def look():  # every VBlank of the emulated display
        global m
        p = tuple(round(g.read(gui + 0x1D8 + 4 * i, "f32"), 4) for i in range(8))
        if any(p):
            seen.setdefault(p, v)
            m = max(m, *map(abs, p))
    g.each = look
    for v in range(240):
        g.step()
    n = max(seen.values()) - min(seen.values())
    print(f"{label:17s} type {ty}: {len(seen)} different places in {n} VBlanks ({60 * len(seen) / max(n, 1):.0f} a second), largest {m:.2f}", flush=True)
    os._exit(0)
