"""Time from a button press to the start of the first picture that shows it, in WideMelon 120's core on the computer.

    HOST=<host binary> .venv/bin/python games/usm120/notes/latency.py ORDER ARM9 [scene ...]
    ORDER: "-" the original at 60, or a file with codes ("games/usm120/codes.txt"). ARM9: 1, 2 or 4

HOST: see host_scenes.py. 8 phases of the press, 2.1 ms apart, over one step (16.7 ms). A picture shows the press when any
pixel of either screen differs from the same run without it. At 120 that is the halfway picture, or the whole one when
that comes first. The whole picture is one refresh (8.4 ms) after the halfway one."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import host_scenes as h

PICTURE = np.dtype([("t", "<f8"), ("k", "<u4"), ("s", "<u4", (2, 192, 256))])
T0 = 2.0
SCENES = {  # name: (state, keys before, key mask, seconds held)
    "jump": ("suburb", "", "2", .3),
    "attack": ("football", "", "1", .3),
    "swing": ("suburb", "0.5:10:4,1.4:2:.1", "2", .3),
    "turn": ("suburb", "0.5:10:RELEASE", "20", .5),     # lets go of RIGHT as LEFT is pressed
    "run": ("chinatown", "", "10", .5),
    "web shot (Y)": ("suburb", "", "800", .3),
    "menu": ("slots", "", "80", .15),
    "stylus": ("suburb", "", f"{0x80000000 | 220 << 8 | 160:X}", .2),
}


def pictures(codes, arm9, name, press):
    st, base, mask, held = SCENES[name]
    base = base.replace("RELEASE", f"{(3.5 if press is None else press) - .5:.4f}")
    keys = ",".join(k for k in (base, press and f"{press:.4f}:{mask}:{held}") if k) or "9:1:.1"
    tag = f"lat{os.getpid()}{SCENES[name][0]}{mask}{press}"
    raw = os.path.join(h.OUT, tag + ".raw")
    h.host(tag, 2.2, "--state-in", h.state(st), "--keys", keys, "--raw", raw, "--raw0", "1.95", "--raw1", "2.2",
           codes=codes, arm9=arm9)
    x = np.fromfile(raw, PICTURE)
    os.remove(raw)
    return x


def main():
    codes, arm9 = sys.argv[1:3]
    codes = None if codes == "-" else codes
    names = sys.argv[3:] or list(SCENES)
    for n in names:
        h.state(SCENES[n][0])
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
        for n in names:
            at = [None] + [T0 + i * .0021 for i in range(8)]
            base, *runs = pool.map(lambda p: pictures(codes, arm9, n, p), at)
            ms = []
            for p, x in zip(at[1:], runs):
                m = min(len(x), len(base))
                d = np.nonzero((x["s"][:m] != base["s"][:m]).any((1, 2, 3)) & (x["t"][:m] > p))[0]
                ms.append((x["t"][d[0]] - p) * 1e3 if len(d) else np.nan)
            print(f"{n:13s} x{arm9}  mean {np.nanmean(ms):5.1f} ms   {np.round(ms, 1)}", flush=True)


if __name__ == "__main__":
    main()
