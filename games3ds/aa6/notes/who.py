"""Who writes this address? The bench core's watchpoints, in a state.

    python games3ds/aa6/notes/who.py STATE ADDR[,ADDR] [FRAMES=8] [KEYS] [FPS=30]"""
import collections
import sys

sys.path.insert(0, "games3ds/aa6/notes")
from aa6 import AA6

st, ad = sys.argv[1:3]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
k = (sys.argv[4] or None) if len(sys.argv) > 4 else None
g = AA6("who", fps=int(sys.argv[5]) if len(sys.argv) > 5 else 30)
g.load(st, 30)
g.go(10, k)
for a in ad.split(","):
    c = collections.OrderedDict()
    for kind, size, val, va, pc, lr in g.watch(int(a, 16), 4, n, k):
        c.setdefault((hex(pc), hex(lr)), []).append(hex(val))
    print(a, *[f"pc {p} lr {l}: {len(v)}x {v[:4]}" for (p, l), v in c.items()], sep="\n  ")
