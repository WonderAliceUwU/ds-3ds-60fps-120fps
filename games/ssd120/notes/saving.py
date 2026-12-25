"""Saves at the save point of a map, turns the console off, starts again from that save and loads it.

    python games/ssd120/notes/saving.py L06_1,L77_1          states of maps.py: Spider-Man appears on the save point

The point's own routine (0x02042A5C) is called from inside the game's loop, since what sets it off was not found by buttons. Four ways: saved and loaded by the original or with the codes. Says if the save is the same byte by byte and where play goes on."""
import os
import sys
from multiprocessing import get_context

import numpy as np
from PIL import Image

from maps import bl, put
from play_stats import ROOT
from wm import M, events, exec_on, hooks_off, keys

OUT, SAVE, POINT = ROOT + "/out/ssd120/", 0x020F0534, 0x02042A5C
WRITE = 0x02035954                        # of the save chip
SITE, STUB = 0x020CF326, 0x02001F80         # a call once a step that the codes leave alone; the free end of the caves


def sram(path):
    b = open(path, "rb").read()
    i = b.rfind(b"NDCS")
    assert int.from_bytes(b[i + 28:i + 32], "little") == 512
    return b[i + 32:i + 544]


def new(p, state=None, sav=None):
    return M("ssd120", refresh=1 + p, arm9=4, state=state, sav=sav, codes=ROOT + "/games/ssd120/codes.txt" if p else None)


def where(m):
    """The save point of the map: the object with its table of functions."""
    for i in np.where(np.frombuffer(m.ram.tobytes(), "<u4") == 0x0212C0DC)[0]:
        if m.r((a := 0x02000000 + 4 * int(i)) + 0x10) >> 22 == 0x02000000 >> 22 and a > 0x02140000:
            return a


def save(a):
    st, p = a
    m, q, tmp = new(p, OUT + f"st/{st}.mln"), 1 + p, OUT + f"save_{st}_{p}"
    m.f(0, n=30 * q)
    hooks_off()
    exec_on(SAVE)
    old = [m.rh(SITE), m.rh(SITE + 2)]
    code = [0xB510, 0x4802, *bl(STUB + 4, POINT), 0xBD10, 0x46C0, where(m) & 0xFFFF, where(m) >> 16]  # push; r0 = point; bl; pop
    put(m, STUB, code)
    put(m, SITE, bl(SITE, STUB))
    exec_on(STUB, SAVE, WRITE)
    n = 0
    for _ in range(20):
        m.f(0)
        n += len(e := events())
        if any(int(x["pc"]) & ~1 == STUB for x in e):
            break
    put(m, SITE, old)
    m.f(0, n=180 * q)
    n += len(events())
    hooks_off()
    m.save(tmp + ".mln")
    s = sram(tmp + ".mln")
    open(tmp + ".sav", "wb").write(s)
    m.shot(tmp + ".png")
    return n, s


def load(a):
    st, p, who = a
    q, ims = 1 + p, []
    m = new(p, sav=OUT + f"save_{st}_{who}.sav")
    for i in range(int(os.environ.get("N", 44))):
        m.f(keys("A") if i % 2 else keys("START"), n=6 * q)
        m.f(0, n=54 * q)
        if i % 4 == 3:
            m.shot(OUT + f"load_{st}_{p}{who}.png")
            ims.append(Image.open(OUT + f"load_{st}_{p}{who}.png").convert("RGB").resize((128, 192)))
    o = Image.new("RGB", (128 * len(ims), 192))
    for i, x in enumerate(ims):
        o.paste(x, (128 * i, 0))
    o.save(OUT + f"load_{st}_{p}{who}.png")


if __name__ == "__main__":
    S = sys.argv[1].split(",")
    with get_context("spawn").Pool(4) as pool:
        r = pool.map(save, [(s, p) for s in S for p in (0, 1)])
        for i, s in enumerate(S):
            (n, a), (n2, b) = r[2 * i:2 * i + 2]
            print(s, "saves", n, n2, "| bytes apart", [j for j in range(512) if a[j] != b[j]], "| used", sum(x != 0xCC for x in a), sum(x != 0xCC for x in b))
        pool.map(load, [(s, p, w) for s in S for p in (0, 1) for w in (0, 1)])
