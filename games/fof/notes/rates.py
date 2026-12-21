"""Look for anything that runs at another speed than the original: compare the pace of every word of RAM.

    HOST=<host binary> .venv/bin/python games/fof/notes/rates.py state.mln [keys] [60|120] [seconds]

Runs the state (melonDS, saved without cheats) in the original and in the patch, takes five pictures of
the main RAM at the same emulated times and prints the words that advance steadily in both but not at the
same pace (or only in one). A counter that the patch forgot shows as x3 (60 fps) or x6 (120 fps).
Expected: the VBlank counter and the scheduler's own counters (x2 at 120 Hz) and the caves' data.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Spider-Man Friend or Foe.nds")
SAVE = os.path.join(ROOT, "out", "fof120", "full.sav")
HOST = os.environ.get("HOST") or sys.exit("set HOST to the host binary of widemelon-120/tools/host")
RUNS = {"original": ("1", "1", None), "60": ("1", "2", "games/fof/codes.txt"),
        "120": ("0", "4", "games/fof120/codes.txt")}


def pictures(ver, state, keys, secs, d):
    refresh, arm9x, codes = RUNS[ver]
    times = [round(1 + i * (secs - 1.2) / 4, 1) for i in range(5)]
    out = os.path.join(d, ver)
    cmd = [HOST, ROM, "--save", SAVE, "--state-in", state, "--secs", str(secs), "--keys", keys, "--dump",
           ",".join(map(str, times)), "--out", out]
    if codes:
        cmd += ["--codes", os.path.join(ROOT, codes)]
    p = subprocess.Popen(cmd, env=dict(os.environ, REFRESH=refresh, ARM9X=arm9x), stdout=subprocess.DEVNULL)
    return p, [f"{out}_{t:05.1f}.ram" for t in times]


def main():
    state, keys = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else ""
    ver = sys.argv[3] if len(sys.argv) > 3 else "120"
    secs = float(sys.argv[4]) if len(sys.argv) > 4 else 6
    with tempfile.TemporaryDirectory() as d:
        runs = [pictures(v, state, keys, secs, d) for v in ("original", ver)]
        for p, _ in runs:
            p.wait()
        for size in ("<i4", "<i2"):
            o, n = (np.array([np.fromfile(f, dtype=size) for f in files]).astype(np.int64) for _, files in runs)
            do, dn = np.diff(o, axis=0), np.diff(n, axis=0)

            def steady(x):  # same direction, every step within 15 % (or 2) of the mean
                m = x.mean(axis=0)
                return (np.abs(m) >= 4) & (np.abs(x - m) <= np.maximum(2, np.abs(m) * .15)).all(axis=0)

            mo, mn = do.mean(axis=0), dn.mean(axis=0)
            so, sn = steady(do), steady(dn)
            still_o, still_n = (do == 0).all(axis=0), (dn == 0).all(axis=0)
            pick = (so & sn & (np.abs(mn - mo) > np.maximum(3, np.abs(mo) * .2))) | (sn & still_o) | (so & still_n)
            step = int(size[2])
            # frame stamps: copies of the counters of passes, the same value (+-2) all over the memory
            vals, count = np.unique(o[0][pick], return_counts=True)
            stamps = {int(v) + k for v, c in zip(vals, count) if c >= 5 for k in range(-2, 3)}
            hidden = 0
            for i in np.flatnonzero(pick)[:3000]:
                if int(o[0][i]) in stamps:
                    hidden += 1
                    continue
                a = 0x02000000 + int(i) * step
                if 0x0237F000 <= a < 0x02380000:
                    continue
                r = f"x{mn[i] / mo[i]:.2f}" if mo[i] else "only here"
                print(f"{size} {a:08X} original {mo[i]:.1f} {ver} {mn[i]:.1f} per step of the test  {r}  first {o[0][i]}")
            print(f"{size}: {hidden} frame stamps not listed")


main()
