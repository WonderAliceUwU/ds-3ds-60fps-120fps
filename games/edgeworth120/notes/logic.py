"""The bench's `logic` with the random numbers fed by the counter of steps in both runs (see sweep.py): all the memory of the
game at every step, the same buttons.    .venv/bin/python games/edgeworth120/notes/logic.py [--drag] SEED STATE...
--drag: strokes of the stylus in place of buttons."""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench120 as b  # noqa: E402
from scenes import drags  # noqa: E402

g = b.Game("edgeworth120")
CODES = os.path.join(ROOT, "out", "edgeworth120", f"codes_rng_{os.getpid()}.txt")
open(CODES, "w").write(re.sub(r"\n0201A678 \w+", "\n0201A678 0211F514", open(g.codes).read()))
g.bench["fix"] = ["0201A678:0211F514"]
a = argparse.Namespace(arm9=4, codes=CODES, secs=5, itself=None)
args = sys.argv[1:]
if args[0] == "--drag":
    args, b.chance, a.secs = args[1:], drags, 20
for st in args[1:]:
    b.logic(g, a, st, int(args[0]))
os.remove(CODES)
