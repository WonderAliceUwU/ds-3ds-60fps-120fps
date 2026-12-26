"""Open the game's main routines directly: write the number at 0x3DE8FC in a running scenario and look.

    rout.py STATE ROUTINE[.SUB[.SUB2]],... [STEPS,STEPS...]      pictures in out/aa4/rout_TAG/   (numbers in decimal)
"""
import os
import sys

sys.path.insert(0, "games3ds/aa4/notes")
from aa4 import AA4

st, jobs = sys.argv[1], sys.argv[2].split(",")
at = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [40, 200]
g = AA4(f"rout_{st}_{jobs[0]}")
for k in jobs:
    g.load(f"out/aa4/{st}.st")
    v = [int(x) for x in k.split(".")] + [0, 0, 0]
    g.write(0x3DE8FC, v[0] | v[1] << 8 | v[2] << 16)
    seen, n = [], 0
    try:
        for t in at:
            while n < t:
                g.step()
                n += 1
                r = g.read(0x3DE8FC)
                if not seen or seen[-1] != r:
                    seen.append(r)
            g.shot(f"r{k}_{t}", 2)
            n += 2
        print(k, "ok", " ".join(r.to_bytes(4, "little").hex() for r in seen[:9]), flush=True)
    except Exception as e:
        print(k, "stopped", e, [hex(x) for x in seen], flush=True)
        os._exit(1)
os._exit(0)
