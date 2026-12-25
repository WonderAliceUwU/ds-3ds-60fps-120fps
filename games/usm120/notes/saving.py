"""Saving with the codes on. The save is 512 bytes; it is read from the emulator's state, the player's file is never written.

    .venv/bin/python games/usm120/notes/saving.py

From power-on: tick both options and lower the music, go back (the game saves), then erase slot 1; original and codes must leave
the same bytes. Each one's save is then started from power-on with the other (codes / original): the same menus must show."""
import os
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from concurrent.futures import ProcessPoolExecutor

import wm

OUT = os.path.join(ROOT, "out", "usm120")
T = lambda k, w=90: [(k, 8), ("", w)]
BOOT = [("", 360)] + T("START", 170) + T("START", 170) + T("A", 110) + T("A", 90)
OPTIONS = BOOT + T("DOWN") + T("DOWN") + T("A", 180)
CHANGE = T("DOWN") + T("A") + T("DOWN") + T("A") + T("DOWN") + T("LEFT") + T("LEFT") + T("B", 240)
ERASE = T("A", 200) + T("UP") + T("A", 150) + T("A", 150) + T("LEFT") + T("A", 240)


def walk(m, w):
    end = m.t
    for k, n in w:
        end += n / 60
        while m.t < end - 1e-6:
            m.f(k)
    return m.screens()


def sram(m, tag):
    p = os.path.join(OUT, tag + ".tmp.mln")
    m.save(p)
    d = open(p, "rb").read()
    os.remove(p)
    first = open(os.path.splitext(m.g.rom)[0] + ".sav", "rb").read()
    return d, first


def write(codes):
    m = wm.M("usm120", 2 if codes else 1, 4, None, codes)
    d, first = sram(m, f"s{codes}")
    at = d.find(first)
    r = []
    for w in (OPTIONS + CHANGE, ERASE):
        r += [walk(m, w), sram(m, f"s{codes}")[0][at:at + 512]]
    return at, first, r


def read(a):
    codes, path, tag = a
    m = wm.M("usm120", 2 if codes else 1, 4, None, codes, path)
    return [walk(m, OPTIONS), walk(m, T("B", 150) + T("A", 220))]


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        o, p = ex.map(write, (False, True))
        print("found at", o[0], p[0])
        jobs = []
        for i, what in ((1, "options"), (3, "erased")):
            print(what, "changed bytes:", sum(x != y for x, y in zip(o[1], o[2][i])), sum(x != y for x, y in zip(p[1], p[2][i])),
                  "original and codes the same:", o[2][i] == p[2][i])
            for c, d in ((True, o[2][i]), (False, p[2][i])):
                f = os.path.join(OUT, f"test_{what}_{int(c)}.sav")
                open(f, "wb").write(d)
                jobs.append((c, f, what))
        r = list(ex.map(read, jobs))
    for i in (0, 2):
        print(jobs[i][2], "started again, pixels apart:", [int((x != y).sum()) for x, y in zip(r[i], r[i + 1])])
    wm.sheet([o[2][0], p[2][0], o[2][2], p[2][2]] + [y for x in r for y in x], os.path.join(OUT, "saving.png"), 6)
