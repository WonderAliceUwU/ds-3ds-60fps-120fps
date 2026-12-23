"""Menus, comic pages and interface: does everything that moves have its in-between places, and does it keep its pace?

    HOST=<host binary> .venv/bin/python games/usm120/notes/menus.py [ARM9, default 0: automatic, x4 at 120 Hz]

HOST: see host_scenes.py, with the option --io of host_steps.diff (one record a refresh: registers, OAM, palettes).
1. Big titles: how many pixels each picture is from the one before, measured on the screen.
2. Menus and pages from a state or from boot: share of refreshes at 120 Hz, different sprite pictures a second while
   something moves, and the time at which each fade starts (loads may be shorter, the menus' own waits may not)."""
import glob
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

import host_scenes as h

REC = np.dtype([("t", "<u4"), ("g", "<u4"), ("now", "<u4"), ("vc", "<u4"), ("more", "<u4", 4), ("A", "<i4", 48),
                ("B", "<i4", 48), ("oam", "<u4", (256, 2)), ("pal", "<u2", 1024), ("vram", "<u4", 41)])
BRIGHT = 41
BOOT = ("6:8:0.2,9:8:0.2,12:1:0.2,14:1:0.2,16:1:0.2,19.5:80:.15,20.2:80:.15,21:1:.2")
WALKS = {   # name: (state or None for boot, seconds, keys, from, to: something moves all the time)
    "levels": ("slots", 13, "0.5:1:.2,3:10:.15,4.5:20:.15,6:20:.15,7.5:40:.15,9:1:.15,11:1:.2", 2, 4),
    "logos and main menu": (None, 26, BOOT, 7, 9),
    "comic page": ("slots", 6.5, h.STATES["football"][2], 3.6, 4.4),
}
TITLES = {"levels, vertical": ("levels", 0, (slice(0, 192), slice(0, 36))), "slots, across": ("slots", 1, (slice(0, 24),))}


def walk(a):
    name, codes, arm9 = a
    st, secs, keys, t0, t1 = WALKS[name]
    tag = f"menus{os.getpid()}{name[:3]}{bool(codes)}"
    path = os.path.join(h.OUT, tag + ".io")
    h.host(tag, secs, *(["--state-in", h.state(st)] if st else []), "--keys", keys, "--io", path, codes=codes, arm9=arm9)
    d = np.fromfile(path, REC)
    os.remove(path)
    t, b = d["t"] / 1e6, d["A"][:, BRIGHT] & 31
    fades = [f"{t[i + 1]:.2f}" for i in range(len(b) - 1) if b[i] in (0, 16) and b[i + 1] != b[i]]
    x = d["oam"][(t >= t0) & (t < t1)]
    return (f"{name:20s} {'120' if codes else 'original':8s} at 120 Hz {100 * (d['now'] == 2).mean():.0f} %, sprite pictures "
            f"{(x[1:] != x[:-1]).any((1, 2)).sum() / (t1 - t0):.0f} a second, fades at {' '.join(fades)}")


def title(a):
    name, codes, arm9 = a
    st, axis, part = TITLES[name]
    tag = f"title{os.getpid()}{st}{bool(codes)}"
    rate, first = (119.652 if codes else 59.826), 2.35
    h.host(tag, first + .4, "--state-in", h.state(st), "--shot", ",".join(f"{first + i / rate:.4f}" for i in range(24)),
           codes=codes, arm9=arm9)
    pics = []
    for f in sorted(glob.glob(os.path.join(h.OUT, tag + "_*.ppm"))):
        pics.append((np.array(Image.open(f))[part]).min(2) > 200)
        os.remove(f)
    cut = (slice(12, -12),) if axis == 0 else (slice(None), slice(12, -12))
    moves = [min(((np.roll(p, d, axis)[cut] != q[cut]).mean(), abs(d), d) for d in range(-12, 13))[2]
             for p, q in zip(pics, pics[1:])]
    return f"{name:20s} {'120' if codes else 'original':8s} pixels between pictures: {' '.join(map(str, moves))}"


def main():
    arm9 = sys.argv[1] if len(sys.argv) > 1 else "0"
    for st in {v[0] for v in (*WALKS.values(), *TITLES.values()) if v[0]}:
        h.state(st)
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as pool:
        for f, names in ((title, TITLES), (walk, WALKS)):
            for r in pool.map(f, [(n, c, a) for n in names for c, a in ((None, "2"), (h.CODES, arm9))]):
                print(r)


if __name__ == "__main__":
    main()
