"""One scene several times: the original against itself (loads falling in another moment) and the patch.   repeat.py GAME SCENARIO MESSAGE [STEPS]
Says in which steps and at which addresses the game's memory differs."""
import collections
import os
import pickle
import struct
import subprocess
import sys

sys.path.insert(0, "games3ds/aat/notes")
import survey

a = sys.argv
if len(a) > 5 and a[5] == "go":
    mode, tag, pre = a[6], a[7], int(a[8])
    survey.run(mode, "x", [(int(a[1]), int(a[2]), int(a[3], 16))], tag, int(a[4]), True, pre)
    os._exit(0)
steps = a[4] if len(a) > 4 else "1500"  # MESSAGE in hexadecimal, 80 = the first
runs = [("orig", "A", 0), ("orig", "B", 7), ("patch", "C", 0)]
for r in runs:
    os.makedirs(f"out/aat/survey/x{r[1]}", exist_ok=True)
[p.wait() for p in [subprocess.Popen([sys.executable, __file__, a[1], a[2], a[3], steps, "go", m, t, str(p)]) for m, t, p in runs]]
L = [{e[0]: e for e in pickle.load(open(f"out/aat/survey/x{t}/{a[1]}_{int(a[2]):02d}_{int(a[3], 16):02x}_{m}.pkl", "rb"))} for m, t, _ in runs]
for k in (1, 2):
    both = sorted(set(L[0]) & set(L[k]))
    bad = [c for c in both if L[0][c][5] != L[k][c][5]]
    where = collections.Counter()
    for c in bad[:200]:
        x, y = (struct.unpack(f"<{survey.SIZE // 4}I", L[i][c][-1]) for i in (0, k))
        where.update(hex(4 * i) for i in range(1, len(x)) if x[i] != y[i] and not (0x14000000 <= x[i] < 0x1C000000 and 0x14000000 <= y[i] < 0x1C000000))
    print("original again" if k == 1 else "patch", f"differs in {len(bad)} of {len(both)} steps", "first", [b - both[0] for b in bad[:5]], where.most_common(14))
