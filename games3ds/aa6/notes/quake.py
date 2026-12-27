"""Screen shake: how often it moves and for how long, original and patch.   python games3ds/aa6/notes/quake.py STATE TYPE"""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import AA6

st, ty = sys.argv[1], int(sys.argv[2])
for label, fps, ips in (("original", 30, 1), ("only the limiter", 120, 0), ("patch", 120, 1)):
    if os.fork():
        os.wait()
        continue
    g = AA6(f"quake{label[0]}{ty}", fps=fps)
    g.load_patch = g.load_patch if ips else lambda: None
    g.load(st, fps)
    gui = g.read(0x67A3EC)
    g.call(0x21E910, g.read(gui + 0x1C8), ty)
    seen, prev, m = {}, None, 0
    v = 0

    def look():  # every VBlank of the emulated display: sAppGUI clears the shake at the start of each update
        global m
        p = tuple(round(g.read(gui + 0x1D8 + 4 * i, "f32"), 4) for i in range(8))
        if any(p):
            seen.setdefault(p, v)
            m = max(m, *map(abs, p))
    g.each = look
    for v in range(240):
        g.step()
    print(f"{label:17s} type {ty}: {len(seen)} different places in {max(seen.values()) - min(seen.values())} VBlanks, largest {m:.2f}", flush=True)
    os._exit(0)
