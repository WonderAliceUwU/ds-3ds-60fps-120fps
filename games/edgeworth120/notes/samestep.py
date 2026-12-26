"""The bench's `same`, with the buttons given by the game's own counter of steps and the random numbers held: a load of the codes
that takes one refresh more does not move the buttons to another step.
    .venv/bin/python games/edgeworth120/notes/samestep.py [--codes FILE] "SCRIPT" STATE..."""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bench120 as b  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--codes")
p.add_argument("--arm9", type=int, default=4)
p.add_argument("script")
p.add_argument("states", nargs="+")
o = p.parse_args()
g = b.Game("edgeworth120")
g.bench["fix"] = ["0201A678:0211F514"]
F = os.path.join(g.out, f"codes_same_{os.getpid()}.txt")
txt, n = re.subn(r"\n0201A678 \w+", "\n0201A678 0211F514", open(o.codes or g.codes).read())
assert n == 1
open(F, "w").write(txt)
a = argparse.Namespace(arm9=o.arm9, codes=F)
seq = b.script(o.script)
for st in o.states:
    shots, start = [], None
    for codes in (False, True):
        m = b.machine(g, codes, st, a)
        start = max(m.r(0x0211F514) + 2, start or 0)
        out, step = [], 0
        for _ in range(len(seq) * m.cfg[0] * 2):
            step = m.r(0x0211F514) - start
            if step >= len(seq):
                break
            m.f(*(seq[step] if step >= 0 else (0, None)))
            if step >= 3:
                x = m.screens()
                out.append((step, x[0].tobytes(), x[1].tobytes()))
        shots.append(out)
    line = f"{st} by steps:"
    for s, name in ((2, "upper screen"), (1, "lower")):
        new, i, miss = shots[1], 0, []
        for step, *x in shots[0]:
            j = next((j for j in range(i, len(new)) if abs(new[j][0] - step) < 4 and new[j][s] == x[s - 1]), None)
            if j is None:
                miss.append(step)
            else:
                i = j
        line += f" {name} {len(shots[0]) - len(miss)} of {len(shots[0])}, missing at {miss[:12]};"
    print(line)
os.remove(F)
