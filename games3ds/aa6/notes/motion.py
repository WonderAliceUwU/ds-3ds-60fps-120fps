"""How long does the movement after a press last? Per VBlank, how much of the bottom and of the top screen changes; pictures, so any screen.

    python games3ds/aa6/notes/motion.py STATE KEY [WAIT=26] [VBLANKS=60]"""
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import numpy as np
from aa6 import AA6

st, key = sys.argv[1:3]
w, n = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((3, 26), (4, 60)))
for fps in (30, 120):
    if os.fork():
        continue
    g = AA6(f"motion{fps}_{os.getpid()}", fps=fps)
    g.load(st, fps)
    g.go(w - 6)
    g.draw(True)
    g.go(6)
    old, r = None, []
    for v in range(n):
        g.step(key if v < 5 else None)
        d, W, h, p = g.fb
        x = np.frombuffer(bytes(d), np.uint8).reshape(h, p)
        if old is not None:
            c = x != old
            r.append((int(c[240:].sum()) // 1000, int(c[:240].sum()) // 1000))
        old = x
    print(fps, "bottom", *[a for a, _ in r], "\n    top", *[b for _, b in r], flush=True)
    os._exit(0)
os.wait(), os.wait()
