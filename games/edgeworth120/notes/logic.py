"""The bench's `logic` with the random numbers fed by the counter of steps in both runs (see sweep.py): all the memory of the
game at every step, the same buttons.    .venv/bin/python games/edgeworth120/notes/logic.py SEED STATE..."""
import argparse
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bench120 as b  # noqa: E402

g = b.Game("edgeworth120")
CODES = os.path.join(ROOT, "out", "edgeworth120", f"codes_rng_{os.getpid()}.txt")
open(CODES, "w").write(re.sub(r"\n0201A678 \w+", "\n0201A678 0211F514", open(g.codes).read()))
g.bench["fix"] = ["0201A678:0211F514"]
a = argparse.Namespace(arm9=4, codes=CODES, secs=5, itself=None)
for st in sys.argv[2:]:
    b.logic(g, a, st, int(sys.argv[1]))
os.remove(CODES)
