"""Every "flash" of a long random play, one by one: a picture unlike both its neighbours while these are alike.

    .venv/bin/python games/edgeworth120/notes/flashes.py [--secs 300] [--seed 5] [--drag] [--free] [--out DIR] STATE

Buttons go by the game's own steps and both runs take the same random numbers (--free: neither, as the bench does). Three runs:
the original, the original at another speed of the ARM9 (what differs there is the game's own) and the codes. Which pictures of the codes
are half way is read from the codes themselves (D in caves/frame.c). A flash of the codes is then
  exact    the game's own picture of a step. Counted as a flash because the pictures at its sides are now half ways, which are more alike
           than two steps are: "exact ones alone" counts again without the half ways, as the original is counted
  half     a half way picture far from both exact ones while they are alike. This is a fault: look at it.
--drag: the random play is with the stylus held and moved, not buttons."""
import argparse
import os
import re
import sys
import zlib

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench120 as b  # noqa: E402
import wm  # noqa: E402
from scenes import drags  # noqa: E402

STEP = 0x0211F514
p = argparse.ArgumentParser()
p.add_argument("--secs", type=int, default=300)
p.add_argument("--seed", type=int, default=5)
p.add_argument("--drag", action="store_true")
p.add_argument("--free", action="store_true")
p.add_argument("--codes")
p.add_argument("--out", default=os.path.join(ROOT, "out", "edgeworth120"))
p.add_argument("states", nargs="+")
o = p.parse_args()
g = b.Game("edgeworth120")
F = o.codes or g.codes
if not o.free:
    g.bench["fix"] = ["0201A678:0211F514"]
    F = os.path.join(g.out, f"codes_flash_{os.getpid()}.txt")
    txt, n = re.subn(r"\n0201A678 \w+", "\n0201A678 0211F514", open(o.codes or g.codes).read())
    assert n == 1
    open(F, "w").write(txt)


def small(q):
    return wm.rgb(q).reshape(2, 48, 4, 64, 4, 3).mean((2, 4))


class Flashes:
    """A picture unlike both neighbours while these are alike, as in the bench's `random`."""
    def __init__(self):
        self.last, self.found = [], []

    def add(self, i, q, w):
        if len(self.last) == 2:
            for s in (0, 1):
                x, y, z = self.last[0][2][s], self.last[1][2][s], w[s]
                away, move = min(np.abs(y - x).mean(), np.abs(y - z).mean()), np.abs(x - z).mean()
                if away > 2 and away > 1.6 * move:
                    self.found.append((self.last[1][0], s, away, move, [self.last[0][1], self.last[1][1], q]))
        self.last = (self.last + [(i, q, w)])[-2:]


def run(st, codes, arm9, seq):
    m = b.machine(g, codes, st, argparse.Namespace(arm9=arm9, codes=F))
    d = m.itcm[0x3000:0x3010]                           # D: VBlanks, ..., VBlank at which this step began; mid, a half way is coming
    start, pics, every, exact, mid = m.r(STEP), [], Flashes(), Flashes(), 0
    for i in range(o.secs * 60 * m.cfg[0]):
        at = i // m.cfg[0] if o.free else m.r(STEP) - start
        m.f(*seq[min(at, len(seq) - 1)])
        q = m.screens()
        w = small(q)
        w32 = d.view("<u4")
        half = bool(codes and w32[0] == w32[2] and mid)
        mid = d[13]
        pics.append((m.r(STEP) - start, zlib.crc32(q[0].tobytes()), zlib.crc32(q[1].tobytes()), half))
        every.add(i, q, w)
        if codes and w32[0] != w32[2]:                  # one a step
            exact.add(i, q, w)
    return pics, every.found, exact.found


for st in o.states:
    seq = (drags if o.drag else b.chance)(o.seed, o.secs * 60)
    A, fa, _ = run(st, False, 4, seq)
    B, fb, _ = run(st, False, 2, seq)
    C, fc, fe = run(st, True, 4, seq)
    name = f"{st} {'drag' if o.drag else 'keys'}{' free' if o.free else ''} seed {o.seed}"
    was = [{x[1 + s] for x in A} for s in (0, 1)]

    def among(P, s):
        return f"{sum(x[1 + s] in was[s] for x in P)} of {len(P)}"
    exact, halves = [x for x in C if not x[3]], [x for x in C if x[3]]
    print(f"{name}: pictures that are also the original's, upper and lower screen: original at ARM9 x2 {among(B, 0)}, {among(B, 1)}; codes, exact "
          f"{among(exact, 0)}, {among(exact, 1)}; half way {among(halves, 0)}, {among(halves, 1)}; steps {A[-1][0]}, {B[-1][0]}, {C[-1][0]}")
    bad = [x for x in fc if C[x[0]][3]]
    print(f"{name}: flashes: original {len(fa)}, at x2 {len(fb)}; codes {len(fc)}: exact {len(fc) - len(bad)}, HALF {len(bad)}; exact ones alone {len(fe)}")
    for i, s, away, move, _ in fc:
        print(f"  step {C[i][0]} screen {s} away {away:.1f} move {move:.1f} {'HALF' if C[i][3] else 'exact'}{', the original has it' if C[i][1 + s] in was[s] else ''}")
    for kind, l in (("half", bad), ("exact", [x for x in fc if not C[x[0]][3]])):
        if l:
            wm.sheet([x for t in l[:16] for x in t[4]], os.path.join(o.out, f"fl_{st}_{o.seed}_{'d' if o.drag else 'k'}{'f' if o.free else ''}_{kind}.png"), 6)
if not o.free:
    os.remove(F)
