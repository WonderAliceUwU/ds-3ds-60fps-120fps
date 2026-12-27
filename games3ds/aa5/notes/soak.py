"""Random play with the patch: keys and touches at random for N VBlanks. Prints, every 3000 VBlanks, updates a second,
script commands run and how much of the heap is mapped; stops if nothing updates.

    python games3ds/aa5/notes/soak.py STATE [N=36000] [SEED=1] [FPS=120]
"""
import os
import random
import sys
import time

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5

st = sys.argv[1]
n, seed, fps = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((2, 36000), (3, 1), (4, 120)))
r = random.Random(seed)
K = ["A"] * 6 + ["B", "UP", "DOWN", "LEFT", "RIGHT", "L", "R", "X", "Y"]
g = AA5(f"soak{seed}_{os.getpid()}", fps=fps)
g.load(st, float(fps))
g.hook(g.SLOT)
g.log_script()
v = c = 0
u = g.updates()
t = time.time()
kinds = set()
mark = 3000
while v < n:
    wait = r.randint(10, 60)
    key, touch = (r.choice(K), None) if r.random() < .8 else (None, (r.randint(5, 315), r.randint(5, 235)))
    for i in range(wait):
        g.touch = touch if i < 5 else None
        g.step(key if i < 5 else None)
        v += 1
        for x, _ in g.events():
            c += 1
            kinds.add(x)
    if v >= mark:
        w = g.updates()
        print(f"VBlank {v} updates/s {(w - u) * 60 / (v - mark + 3000):.1f} commands {c} kinds {len(kinds)} {time.time() - t:.0f} s", flush=True)
        if w == u:
            g.shot("frozen", 3)
            sys.exit("FROZEN")
        u, mark = w, v + 3000
g.shot("end", 3)
g.save_state("out/aa5/soak.st")
