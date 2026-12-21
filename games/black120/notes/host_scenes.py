"""Pokemon Black and White 2 in WideMelon 120's core (widemelon-120/tools/host): the original, the 60 fps code
and the 120 fps code, same keys at the same emulated times.

    HOST=<host binary> .venv/bin/python games/black120/notes/host_scenes.py black|white2 [scene ...]

Builds its own states in out/<game>120/ with the cheats off (Black: from "roms/Pokemon Black.sav", White 2:
a new game from boot; the first run takes about 1-2 minutes), then per scene prints a table with
  - end position of the player and the worst difference with the original at the same time (tiles)
  - different images a second, share of frames at 120 Hz
  - "same picture": consecutive top-screen pictures that are exactly one of the original's. Standing still all
    must be. Walking at 120, one in four: the other three are the new ones in between (all different)
"""
import collections
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image

ROOT = os.path.abspath(__file__ + "/../../../..")
KEY = dict(A=1, B=2, SELECT=4, START=8, RIGHT=0x10, LEFT=0x20, UP=0x40, DOWN=0x80, R=0x100, L=0x200, X=0x400, Y=0x800)
HZ = 59.8260982880808
VERSIONS = {"original": ("1", "1", None), "60": ("1", "2", ""), "120": ("0", "4", "120"),
            "120, ARM9 x2": ("0", "2", "120"), "120 code, no 120 Hz": ("1", "2", "120")}
# scripts: N = wait N/60 s, KEY:N = hold, KEY / KEYxM = tap (6 + 20 frames) M times, touch:x,y
GAMES = {
    "black": {
        "rom": "roms/Pokemon Black.nds", "save": "roms/Pokemon Black.sav",
        "states": {  # name: (from, script)
            "bedroom": (None, "600 " + "30 A 4 " * 12 + "300"),
            "downstairs": ("bedroom", "UP:16 UP:16 RIGHT:48 UP:16 UP:16 RIGHT:32 300 Ax120 60"),
            "outside": ("downstairs", "RIGHT:16 DOWN:120 200 Ax100 60 DOWN:16 B+RIGHT:64 B+UP:150 30"),
            "route1": ("outside", "Ax70 60 DOWN:16 B+RIGHT:64 B+UP:150 30"),
            "bike": ("route1", "30 X 60 touch:64,95 90 touch:12,180 60 touch:185,71 40 touch:190,133 200"),
            "city": ("route1", "30 X 60 touch:64,48 120 touch:60,85 60 touch:185,108 200 touch:157,98 60 "
                               "touch:130,130 60 A 400 A 660"),
        },
        "scenes": {  # name: (state, script, player x address, picture window start, what)
            "route1": ("route1", "6 UP:48 B+DOWN:48 B+LEFT:64 UP:64 20", 0x02252728, .3, "Route 1: walk and run"),
            "grass": ("route1", "UP:100 " + "UP:32 DOWN:32 " * 3, 0x02252728, 1, "Route 1: walk into the tall grass"),
            "bike": ("bike", "6 DOWN:40 UP:60 LEFT:30 RIGHT:60 20", 0x02252728, 1.1, "Route 1 on the bicycle"),
            "city": ("city", "6 DOWN:32 LEFT:100 B+RIGHT:100", 0x02252C28, 1, "large city at night"),
            "idle": ("city", "150", 0x02252C28, 1, "same city, standing still"),
        }},
    "white2": {
        "rom": "roms/Pokemon - White Version 2.nds", "save": None,
        "states": {
            "intro": (None, "900 START 60 A 60 A 60 A 200 Ax20 60 Ax20 60"),
            "names": ("intro", "Ax60 60"),
            "names2": ("names", "Ax60 600 Ax30 300"),
            "bedroom": ("names2", "1500 Ax60 120 LEFT:16 30"),
            "mother": ("bedroom", "RIGHT:64 DOWN:96 RIGHT:64 DOWN:96 LEFT:96 DOWN:96 UP:64 RIGHT:64 Ax40 60 DOWN:64 LEFT:32 DOWN:64"),
            "outside": ("mother", "Bx25 60 DOWN:20 LEFT:80 DOWN:80 200"),
        },
        "scenes": {
            "bedroom": ("bedroom", "6 LEFT:48 RIGHT:48 DOWN:64 LEFT:60", 0x0223DA28, 2.2, "walk around the bedroom"),
            "outside": ("outside", "Bx3 20 DOWN:32 B+LEFT:64 RIGHT:80 UP:32", 0x0223DA28, 2.5, "walk and run outdoors"),
            "idle": ("outside", "Bx3 200", 0x0223DA28, 2.5, "outdoors, standing still"),
        }},
}


def keys(script):
    t, out = 0, []
    for item in script.split():
        tap = re.fullmatch(r"([A-Z+]+?)(?:x(\d+))?", item)
        if item.isdigit():
            t += int(item)
        elif item.startswith("touch:"):
            x, y = map(int, item[6:].split(","))
            out.append((t, 0x80000000 | x << 8 | y, 6))
            t += 26
        elif ":" in item:
            k, n = item.split(":")
            out.append((t, sum(KEY[a] for a in k.split("+")), int(n)))
            t += int(n)
        else:
            for _ in range(int(tap[2] or 1)):
                out.append((t, sum(KEY[a] for a in tap[1].split("+")), 6))
                t += 26
    return ",".join(f"{a / 60:.4f}:{m:x}:{n / 60:.4f}" for a, m, n in out), t / 60


def host(game, version, script, secs, *opts, watch=()):
    refresh, arm9, codes = VERSIONS[version]
    cmd = [HOST, os.path.join(ROOT, GAMES[game]["rom"]), "--secs", f"{secs:.4f}", "--keys", keys(script)[0], *opts]
    if codes is not None:
        cmd += ["--codes", os.path.join(ROOT, "games", game + codes, "codes.txt")]
    if watch:
        cmd += ["--watch", ",".join(f"{a:X}" for a in watch)]
    env = dict(os.environ, REFRESH=refresh, ARM9X=arm9, REP=f"{secs - .02:.4f}")
    text = subprocess.run(cmd, env=env, capture_output=True, text=True).stdout
    w = collections.defaultdict(list)
    for t, a, v in re.findall(r"^W (\S+) (\S+) (\S+)", text, re.M):
        w[int(a, 16)].append((float(t), int(v)))
    m = re.search(r"that change ([\d.]+), at 120 Hz (\d+)", text)
    return w, (float(m[1]), int(m[2])) if m else (0, 0)


def state(game, name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        src, script = GAMES[game]["states"][name]
        save = GAMES[game]["save"]
        opts = ["--state-in", state(game, src)] if src else ["--save", os.path.join(ROOT, save)] if save else []
        host(game, "original", script, keys(script)[1] + .3, *opts, "--state-out", path)
    return path


def pictures(game, version, st, script, t0, n):
    """n consecutive top-screen pictures from t0. The host names pictures with 0.1 s of precision, so each
    run takes one every 0.1 s and several runs with different phases fill the gaps."""
    rate = HZ * (2 if version.startswith("120") and VERSIONS[version][0] == "0" else 1)
    per, got = int(rate / 10) + 2, {}
    d = os.path.join(OUT, "pictures " + version)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)

    def one(p):
        ts = {k: t0 + (k + .5) / rate for k in range(p, n, per)}
        host(game, version, script, t0 + n / rate + .1, "--state-in", st, "--shot",
             ",".join(f"{t:.5f}" for t in ts.values()), "--out", os.path.join(d, str(p)))
        return {k: os.path.join(d, f"{p}_{t:05.1f}.ppm") for k, t in ts.items()}
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, range(min(per, n))):
            got.update(r)
    return [np.asarray(Image.open(got[k]).convert("RGB").crop((0, 0, 256, 192))) for k in range(n)]


def at(series, t):
    v = series[0][1]
    for a, b in series:
        if a > t + 1e-9:
            break
        v = b
    return v


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in GAMES:
        raise SystemExit(__doc__)
    game = sys.argv[1]
    global OUT
    OUT = os.path.join(ROOT, "out", game + "120")
    os.makedirs(OUT, exist_ok=True)
    scenes = GAMES[game]["scenes"]
    names = sys.argv[2:] or list(scenes)
    print("| Scene | Version | End x, z (tiles) | Worst difference | Different images/s | At 120 Hz | Same picture as the original |")
    print("|---|---|---|---|---|---|---|")
    for name in names:
        st, script, x, t0, what = scenes[name]
        st, secs = state(game, st), keys(script)[1] + .1
        with ThreadPoolExecutor(3) as ex:
            res = dict(zip(VERSIONS, ex.map(lambda v: host(game, v, script, secs, "--state-in", st, watch=(x, x + 8)), VERSIONS)))
        o = res["original"][0]
        ref = pictures(game, "original", st, script, t0 - .1, 34)
        for v, (w, (images, hz)) in res.items():
            worst = max(abs(at(w[a], i / 60) - at(o[a], i / 60)) for a in (x, x + 8) for i in range(int(secs * 60))) / 65536
            same = "—"
            if v in ("60", "120"):
                n = 40 if v == "120" else 20
                p = pictures(game, v, st, script, t0, n)
                same = f"{sum(any(np.array_equal(i, r) for r in ref) for i in p)} of {n}"
            print(f"| {name if v == 'original' else ''} | {v} | {w[x][-1][1] / 65536:.2f}, {w[x + 8][-1][1] / 65536:.2f} | "
                  f"{'—' if v == 'original' else f'{worst:.2f}'} | {images:.0f} | {hz} % | {same} |", flush=True)
    print()
    for name in names:
        print(f"- {name}: {scenes[name][4]}")


if __name__ == "__main__":
    HOST = os.environ.get("HOST") or sys.exit("set HOST to the host binary of widemelon-120/tools/host")
    main()
