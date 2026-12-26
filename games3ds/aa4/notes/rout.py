"""Open the game's main routines directly: write the number at 0x3DE8FC in a running scenario and look.

    rout.py STATE FIRST LAST [SUB] [STEPS,STEPS...]      pictures in out/aa4/rout_TAG/
"""
import os
import sys

sys.path.insert(0, "games3ds/aa4/notes")
from aa4 import AA4

st, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
sub = int(sys.argv[4]) if len(sys.argv) > 4 else 0
at = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else [40, 200]
g = AA4(f"rout_{st}_{a}")
for k in range(a, b + 1):
    g.load(f"out/aa4/{st}.st")
    g.write(0x3DE8FC, k | sub << 8)
    seen, n = [], 0
    try:
        for t in at:
            while n < t:
                g.step()
                n += 1
                r = g.read(0x3DE8FC)
                if not seen or seen[-1] != r:
                    seen.append(r)
            g.shot(f"r{k:02d}_{sub}_{t}", 2)
            n += 2
        print(k, "ok", " ".join(r.to_bytes(4, "little").hex() for r in seen[:9]), flush=True)
    except Exception as e:
        print(k, "stopped", e, [hex(x) for x in seen], flush=True)
        os._exit(1)
os._exit(0)
