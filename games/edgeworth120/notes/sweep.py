"""A short pass over many states, one line each: pictures of the original that appear with the codes, groups that disagree
half way, steps, freezes, flashes.    .venv/bin/python games/edgeworth120/notes/sweep.py t1_00 t1_01 ...

The random numbers use a counter of VBlanks, so a shake of the screen is another one in each run. Here, and only here, both
runs use the counter of steps instead: then `same` also says something of the scenes that shake."""
import argparse
import contextlib
import io
import os
import re
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import bench120 as b  # noqa: E402

g = b.Game("edgeworth120")
CODES = os.path.join(ROOT, "out", "edgeworth120", f"codes_rng_{os.getpid()}.txt")
s = open(g.codes).read()
assert "\n0201A678 " in s
open(CODES, "w").write(re.sub(r"\n0201A678 \w+", "\n0201A678 0211F514", s))
g.bench["fix"] = ["0201A678:0211F514"]
a = argparse.Namespace(arm9=4, codes=CODES, secs=4, itself=None)
SCRIPT = "_*20 A*4 _*30 RIGHT*25 A*4 _*10 LEFT*15 DOWN+B*15"
for st in sys.argv[1:]:
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        b.same(g, a, st, SCRIPT)
        b.shake(g, a, st, SCRIPT)
        b.random_play(g, a, st, 3)
    o = f.getvalue()

    def q(r):
        return (re.search(r, o) or [0, "?"])[1]
    print(st, "same", q(r"same: (\d+ of \d+)"), "| moving", q(r"shake: (\d+)"), "disagree", q(r"between, (\d+)"), "| 3D 99 %", q(r"99 % under ([\d.]+)"),
          "| steps", q(r"steps (\d+ and \d+)"), "still", q(r"picture ([\d.]+ and [\d.]+)"), "flashes", q(r"flashes (\d+ and \d+)"),
          "stuck", q(r"at 60: (\[.*?\])"), "WARNING" if "WARNING" in o else "", flush=True)
os.remove(CODES)
