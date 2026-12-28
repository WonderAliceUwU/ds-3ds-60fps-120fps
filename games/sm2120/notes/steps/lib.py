"""Shared by the scripts of this folder: the original at ARM9 x2 and the codes at 120 Hz, x4, stopped at the ends of whole steps."""
import os, sys
sys.path.insert(0, os.path.abspath(__file__ + "/../../../../../tools"))
from wm import *
import wm
from bench120 import script, chance
PHASE = 0x023E4078      # 0: the first half of a step has just ended
END = 0x02000964        # main loop, after a pass
HERO = 0x0202A424       # update of the hero, r0


def machine(st, new, arm9=None):
    """The game at a state: as it is, or with the codes."""
    return M("sm2120", 2 if new else 1, arm9 or (4 if new else 2), st, codes=os.environ.get("CODES", True) if new else False)


def play(m, new, seq, n, each, extra=(), hook=None):
    """Plays n steps of the original; each(k, m) after every whole step. Keys go by whole steps in both."""
    c = [0]
    def cb(pc, r):
        if pc != END:
            return hook(pc, r) if hook else None
        if not new or c[0] == 0 or m.r(PHASE) != 0:      # the first: before any step
            c[0] += 1
            if c[0] <= n:
                each(c[0], m)
    cc = CALLBACK(cb); L.wm_cb(C.cast(cc, P)); exec_on(END, *extra); fr = was = 0
    while c[0] < n and fr < 6 * n + 200:
        i, was = (was if new else c[0]), c[0]           # a refresh later in the codes: both see a key in the same step
        m.f(*seq[min(i, len(seq) - 1)]); fr += 1
    hooks_off()
    return c[0]
