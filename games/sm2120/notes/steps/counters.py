"""counters.py state... : every `add/sub #n, then store` of the game (counters.txt), how often it runs in the original and with the codes.
With the codes one that runs twice as often counts twice as fast, unless its store is one of the sites of build_codes.py."""
from lib import *
import re
A = {}
for l in open(os.path.dirname(os.path.abspath(__file__)) + "/counters.txt"):
    if re.match(r"[0-9A-F]{8} ", l): A[int(l[:8], 16)] = l.strip()
SITES = {int(x, 16) for x in re.findall(r"\(0x([0-9A-F]{8}), \"", open(ROOT + "/games/sm2120/notes/build_codes.py").read())}
Q = "_*20 RIGHT*40 B*12 _*30 A*8 _*12 A*8 _*12 X*8 _*20 Y*20 _*20 LEFT*60 L*30 _*60"
tot = {}
for st in sys.argv[1:]:
    for new in (0, 1):
        m = machine(st, new); k = 2 if new else 1
        wm.exec_on(*A); wm.events()
        for q in script(Q):
            m.f(*q, n=k)
            for pc, n in zip(*np.unique(wm.events()["pc"], return_counts=True)): tot.setdefault(int(pc), [0, 0])[new] += int(n)
        wm.hooks_off()
print(len(tot), "of", len(A), "ran")
for pc, (o, c) in sorted(tot.items()):
    if c > 1.4 * o and c > 6 and pc not in SITES: print(f"{o:6} {c:6}", A[pc])
