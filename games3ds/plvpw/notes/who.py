"""Who writes an address: who.py STATE|PLACE KEYS VBLANKS ADDR[ ADDR...] [patch]"""
import collections
import os
import sys

sys.path.insert(0, "games3ds/plvpw/notes")
from pl import PL, Bench
from same import SCRIPTS

a = sys.argv[1:]
patch = a[-1] == "patch" and bool(a.pop())
g = PL(f"who{os.getpid()}", fps=120 if patch else 60)
g.load(a[0] if a[0].endswith(".st") else "out/pl/base.st", patch=patch)
b = Bench(g)
if not a[0].endswith(".st"):
    b.goto(*[int(x) for x in a[0].split(",")])
f = SCRIPTS[a[1]]()
g.write(b.STOP, 0xFFFFFFFF)
b.fill(f, 1 << 30)
for x in a[3:]:
    g.watch_add(int(x, 16), 4)
g.watch_hits()
c, vals = collections.Counter(), {}
for i in range(int(a[2])):
    b.fill(f, 1 << 30)
    g.go(1)
    for k, s, v, va, pc, lr in g.watch_hits():
        c[hex(va), hex(pc), hex(lr)] += 1
        vals.setdefault(hex(va), []).append(hex(v))
for k, n in c.most_common(30):
    print(n, k)
for k, v in vals.items():
    print(k, len(v), v[:12])
sys.stdout.flush()
os._exit(0)
