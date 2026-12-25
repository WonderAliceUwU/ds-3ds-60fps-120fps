"""Menus and comics that bench120.py has no state for: pictures a second and where each walk ends, original against codes.

    .venv/bin/python games/usm120/notes/places.py [name ...]

Needs the states `mainmenu`, `options` and lv<id> (levels.py). A walk is a list of (buttons, refreshes at 60 Hz).
"best" is the best stretch of half a second: a place that moves all the time gives about 120 there and half in the original."""
import os
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import wm

T = lambda k, w=90: [(k, 8), ("", w)]
QUIT = T("START") + T("DOWN", 24) + T("DOWN", 24) + T("A") + T("LEFT", 20) + T("A", 700)
WALKS = {
    "credits": ("options", T("UP", 60) * 4 + T("A", 900)),
    "options": ("options", (T("UP", 30) + T("A", 40)) * 2 + T("RIGHT", 30) * 3 + T("B", 90)),
    "erase slot": ("mainmenu", T("UP", 60) + T("UP", 60) + T("A", 200) + T("UP", 60) + T("A", 120) + T("B", 120) + T("B", 120)),
    "new game": ("mainmenu", T("UP", 60) + T("UP", 60) + T("A", 200) + T("DOWN", 60) + T("A", 900)),
    **{f"comic {i}": (f"lv{i}", QUIT) for i in (0, 1, 2, 4, 6, 7, 10, 12, 13, 15, 17, 18, 19, 20, 21, 22, 23, 25, 26)},
}


def run(a):
    name, codes = a
    st, walk = WALKS[name]
    m = wm.M("usm120", 2 if codes else 1, 4, st, codes)
    last, new, dead, stop, end = m.screens(), [], False, 0, 0.0
    m.t = 0.0
    for k, n in walk:
        end += n / 60
        while m.t < end - 1e-6:
            m.f(k)
            q = m.screens()
            new.append((m.t, (q != last).any()))
            last = q
            stop = stop + 1 if m.regs()[15] >> 8 == 0xFFFF01 else 0      # the BIOS: also a normal place, for a moment
            dead |= stop > 60
    t = np.array([x for x, y in new if y])
    if len(t) == 0:
        return 0, 0, last, dead, t
    per = [int(((t >= s) & (t < s + 0.5)).sum()) * 2 for s in np.arange(0, end, 0.1)]
    return len(t) / end, max(per), last, dead, np.array(per)


if __name__ == "__main__":
    names = sys.argv[1:] or list(WALKS)
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        r = list(ex.map(run, [(n, c) for n in names for c in (False, True)]))
    for n, o, p in zip(names, r[::2], r[1::2]):
        fast = lambda v, lim: int((v[4] >= lim).sum()) / 10
        print(f"{n}: mean {o[0]:.0f} / {p[0]:.0f}, best {o[1]} / {p[1]}, seconds that move all the time "
              f"{fast(o, 56)} / {fast(p, 112)}; last picture {int((o[2] != p[2]).sum())} px apart{' ABORT ' + str((o[3], p[3])) if o[3] or p[3] else ''}")
    wm.sheet([x for a in r for x in (a[2],)], os.path.join(ROOT, "out", "usm120", "places.png"), 8)
