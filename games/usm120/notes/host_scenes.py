"""The original and the 120 fps code in WideMelon 120's core on the computer, step by step.

    HOST=<host binary> .venv/bin/python games/usm120/notes/host_scenes.py [scene ...]          # table
    HOST=<host binary> .venv/bin/python games/usm120/notes/host_scenes.py --soak [seconds]     # random keys

HOST is widemelon-120/tools/host built with host_steps.diff (this folder) applied to a copy of its host.cpp. The
diff adds keys and memory dumps by game step instead of by time, and raw frames, so both runs get the same input.
The ROM's .sav (17 % of the game or more) is copied to out/usm120/, where the states of each level are made too, with
the original game. Without it only the football field (a new game) can be reached.

For each scene:  steps and different images a second, share of refreshes at 120 Hz.
  memory   words that differ in the game's heap (0x02160000-0x023C0000) at the same step, the best of a few steps in a
           row (a dump may fall in the middle of a step): 0 = the logic is the original's, bit by bit
  whole    pictures of the 120 run that must be the original's: how many are, pixel by pixel, and the pixels of 49152
           that differ, median and worst. They are the pointer to the next goal and other sprites, half a step away on
           purpose (sprites.s), textures that change one refresh sooner or later, and the web line
  halfway  the pictures between: their distance to both neighbours over the distance between these (0.5 to 0.8), and
           how many are further from one than the neighbours are from each other"""
import os
import random
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Ultimate Spiderman.nds")
OUT = os.path.join(ROOT, "out", "usm120")
CODES = os.path.join(ROOT, "games", "usm120", "codes.txt")
HOST = os.path.abspath(os.environ.get("HOST") or sys.exit("set HOST to the host binary (see the top of this file)"))
STEPS = "0213CF4C"      # game steps

BOOT = "6:8:0.2,9:8:0.2,12:1:0.2,14:1:0.2,16:1:0.2,17.2:80:.15,18.5:1:0.2,21:1:0.2"
SKIP = ",6:1:.15,8:1:.15,10:1:.15,12:1:.15,14:1:.15"
STATES = {  # name: (from, seconds, keys)
    "slots": (None, 23.5, BOOT),
    "levels": ("slots", 5, "0.5:1:.2"),
    "chinatown": ("levels", 20, "0.5:1:.15,4:1:.15" + SKIP),
    "park": ("levels", 20, "0.5:20:.15,2:1:.15" + SKIP),
    "suburb": ("levels", 20, "0.5:20:.15,2:20:.15,3.5:1:.15" + SKIP),
    "football": ("slots", 17, "0.5:80:.15,1.8:1:.2,4.5:1:.2,6.5:1:.2,8.5:1:.2,10.5:1:.2"),
}
SCENES = {  # name: (state, seconds, keys by step, from, to: seconds of pictures compared, 3D screen, what)
    "walk": ("chinatown", 4, "20:10:200", 1, 2, 0, "run right"),
    "jump": ("suburb", 4, "20:10:250,40:2:12", .7, 1.7, 0, "run and jump"),
    "swing": ("suburb", 4, "20:10:60,40:2:12,70:2:200", 1.2, 2.2, 0, "web swing"),
    "wall": ("chinatown", 5, "18:20:660,42:2:9,102:2:9,162:2:9,180:40:480", 2, 4, 0, "climb a wall"),
    "venom": ("park", 5, "18:10:900,48:1:6,69:1:6,90:1:6,60:2:6,138:2:6,216:2:6", 3, 4.5, 1, "tentacles, jumps"),
    "fight": ("football", 4, "20:10:40,65:1:8,90:1:8,110:1:8,140:2:12", 1, 2.5, 0, "football field: blows"),
}


def host(name, secs, *args, codes=None, arm9="1"):
    os.makedirs(OUT, exist_ok=True)
    sav, copy = ROM[:-4] + ".sav", os.path.join(OUT, name + ".sav")
    cmd = [HOST, ROM, "--secs", str(secs), "--out", os.path.join(OUT, name), *args]
    if os.path.exists(sav):
        shutil.copyfile(sav, copy)
        cmd += ["--save", copy]
    if codes:
        cmd += ["--codes", codes]
    env = dict(os.environ, REFRESH="0" if codes else "1", ARM9X=arm9, REP=str(secs))
    text = subprocess.run(cmd, env=env, capture_output=True, text=True).stdout
    if os.path.exists(copy):
        os.remove(copy)
    return text


def state(name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        src, secs, keys = STATES[name]
        host("make_" + name, secs, *(["--state-in", state(src)] if src else []), "--keys", keys, "--state-out", path)
    return path


def stats(text):
    m = re.search(r"images ([\d.]+) a second, that change ([\d.]+), at 120 Hz (\d+)%", text)
    return m.groups() if m else ("?", "?", "?")


def scene(name):
    st, secs, keys, t0, t1, screen, what = SCENES[name]
    dumps = list(range(150, 162))
    res = {}
    for ver, codes, arm9 in (("o", None, "1"), ("x", CODES, "4")):
        tag, raw = name + ver, os.path.join(OUT, name + ver + ".raw")
        text = host(tag, secs, "--state-in", state(st), "--gkeys", keys, "--gdump", ",".join(map(str, dumps)),
                    "--watch", STEPS, "--raw", raw, "--raw0", str(t0), "--raw1", str(t1), codes=codes, arm9=arm9)
        rows = [ln.split() for ln in text.splitlines() if ln.startswith("W ")]
        pics = np.fromfile(raw, dtype=[("t", "<f8"), ("k", "<u4"), ("s", "<u4", (2, 192, 256))])["s"][:, screen]
        os.remove(raw)
        heap = {}
        for d in dumps:
            p = os.path.join(OUT, f"{tag}_g{d}.ram")
            heap[d] = np.fromfile(p, "<u4")[0x160000 // 4:0x3C0000 // 4]
            os.remove(p)
        rgb = np.stack([pics >> 16 & 255, pics >> 8 & 255, pics & 255], -1).astype("i2")
        res[ver] = ((int(rows[-1][3]) - int(rows[0][3])) / secs, stats(text), heap, rgb)
    (so, io, ho, o), (sx, ix, hx, x) = res["o"], res["x"]
    mem = min(int((ho[a] != hx[b]).sum()) for a in dumps for b in dumps if abs(a - b) < 2)
    near = lambda f: min(int((f != g).any(-1).sum()) for g in o)     # noqa: E731
    par = min((0, 1), key=lambda p: sum(near(f) for f in x[p::2][5:12]))
    whole = x[par::2]
    px = [near(f) for f in whole[2:-2]]
    dist = lambda a, b: float(np.abs(a - b).mean())     # noqa: E731
    half = [(dist(x[i - 1], x[i]), dist(x[i], x[i + 1]), dist(x[i - 1], x[i + 1]))
            for i in range(par + 1, len(x) - 1, 2)]
    ratio = np.mean([(a + b) / 2 / max(c, 1e-6) for a, b, c in half])
    out = sum(c > .05 and max(a, b) > 1.02 * c for a, b, c in half)
    return (f"| {name}: {what} | {so:.1f} / {sx:.1f} | {io[1]} / {ix[1]} | {ix[2]} % | {mem} | "
            f"{px.count(0)} of {len(px)}, {int(np.median(px))}, {max(px)} | {ratio:.2f}, {out} of {len(half)} |")


def random_keys(seed, secs):
    r, k, t = random.Random(seed), [], .3
    while t < secs:
        d, n = r.choice(["10"] * 5 + ["20", "40", "80", "50", "60"]), r.uniform(.3, 3)
        k.append(f"{t:.2f}:{d}:{n:.2f}")
        t += n
    t = .5
    while t < secs:
        n = r.choice([.08, .1, .2, .8])
        k.append(f"{t:.2f}:{r.choice(['2'] * 4 + ['1'] * 4 + ['800', '200', '100', '400'])}:{n:.2f}")
        t += n + r.uniform(.05, .6)
    return ",".join(k)


def soak(job):
    st, seed, arm9, secs = job
    text = host(f"soak{st}{seed}{arm9}", secs, "--state-in", state(st), "--keys", random_keys(seed, secs),
                "--watch", STEPS, codes=CODES, arm9=arm9)
    last, prev, n = 0, None, 0
    for ln in text.splitlines():
        if ln.startswith("W "):
            _, t, _, v = ln.split()
            if v != prev:
                last, prev, n = float(t), v, n + 1
    return f"{st} seed {seed} ARM9 x{arm9}: {n} steps in {secs} s, the last at {last:.1f}, images {stats(text)}"


def main():
    if sys.argv[1:2] == ["--soak"]:     # steps also stop in loading, the "retry" screen and comics: look at those
        secs = int(sys.argv[2]) if len(sys.argv) > 2 else 45
        levels = ("football", "suburb", "park", "chinatown")
        for lv in levels:
            state(lv)
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
            for r in pool.map(soak, [(lv, i, "4", secs) for i, lv in enumerate(levels, 1)]):
                print(r)
        return
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        state(SCENES[n][0])
    print("| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Memory | Whole | Halfway |")
    print("|---|---|---|---|---|---|---|")
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
        for r in pool.map(scene, names):
            print(r)


if __name__ == "__main__":
    main()
