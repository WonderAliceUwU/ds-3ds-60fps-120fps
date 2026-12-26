"""Who writes an address: python games3ds/aa5/notes/who.py STATE ADDR[,ADDR] [FPS=60] [VBLANKS=20]   -> pc, lr, times, last values"""
import collections
import struct
import sys

sys.path.insert(0, "games3ds/aa5/notes")
from aa5 import AA5

fps = int(sys.argv[3]) if len(sys.argv) > 3 else 60
g = AA5("who", fps=fps)
g.load(sys.argv[1], fps)
for a in sys.argv[2].split(","):
    a = int(a, 16)
    g.watch_add(a, 4)
    g.go(int(sys.argv[4]) if len(sys.argv) > 4 else 20)
    c = collections.defaultdict(list)
    for k, n, v, va, pc, lr in g.watch_hits():
        c[hex(pc), hex(lr), n].append(v)
    g.watch_clear()
    print(hex(a), *[(k, len(v), ["%.4g" % struct.unpack("<f", struct.pack("<I", x))[0] for x in v[-6:]]) for k, v in c.items()], sep="\n   ")
