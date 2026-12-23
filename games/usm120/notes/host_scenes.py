"""The original and the 120 fps code in WideMelon 120's core on the computer, step by step.

    HOST=<host binary> .venv/bin/python games/usm120/notes/host_scenes.py [scene ...]          # table
    HOST=<host binary> .venv/bin/python games/usm120/notes/host_scenes.py --soak [seconds]     # random keys

HOST is widemelon-120/tools/host built with host_steps.diff (this folder) applied to a copy of its host.cpp. The
diff adds keys and memory dumps by game step instead of by time, and raw frames, so both runs get the same input.
The ROM's .sav (17 % of the game or more) is copied to out/usm120/, where the states of each level are made too, with
the original game. Without it only the football field (a new game) can be reached.

(The memory is compared by same_state.py.) For each scene:  steps and different images a second, share of refreshes at 120 Hz.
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
LEVEL = "02143928"      # number of the level. Written in the menu, it opens any of them without touching the save
STATES = {  # name: (from, seconds, keys[, level])
    "slots": (None, 23.5, BOOT),
    "levels": ("slots", 5, "0.5:1:.2"),
    "chinatown": ("levels", 20, "0.5:1:.15,4:1:.15" + SKIP),
    "park": ("levels", 20, "0.5:20:.15,2:1:.15" + SKIP),
    "suburb": ("levels", 20, "0.5:20:.15,2:20:.15,3.5:1:.15" + SKIP),
    "football": ("slots", 17, "0.5:80:.15,1.8:1:.2,4.5:1:.2,6.5:1:.2,8.5:1:.2,10.5:1:.2"),
    "office": ("levels", 20, "0.5:1:.15,4:1:.15" + SKIP, 3),
    "thug": ("office", 3.25, "0:10:1.7,1.9:1:.1,2.4:10:.6"),        # one enemy in front, indoors
    "town": ("levels", 20, "0.5:1:.15,4:1:.15" + SKIP, 8),
    "street": ("town", 5.5, "0.30:10:1.00,1.30:10:2.12,3.42:10:2.52,0.50:800:0.1,0.71:800:0.1,1.25:2:0.7,2.13:1:0.1,2.63:2:0.1,"
                            "3.21:2:0.1,3.69:2:0.1,3.87:2:0.1,4.21:2:0.2,4.81:1:0.1,5.31:800:0.1,5.49:2:0.7"),      # several enemies, outdoors
}
SCENES = {  # name: (state, seconds, keys by step, from, to: seconds of pictures compared, 3D screen, what)
    "walk": ("chinatown", 4, "20:10:200", 1, 2, 0, "run right"),
    "jump": ("suburb", 4, "20:10:250,40:2:12", .7, 1.7, 0, "run and jump"),
    "swing": ("suburb", 4, "20:10:60,40:2:12,70:2:200", 1.2, 2.2, 0, "web swing"),
    "wall": ("chinatown", 5, "18:20:660,42:2:9,102:2:9,162:2:9,180:40:480", 2, 4, 0, "climb a wall"),
    "venom": ("park", 5, "18:10:900,48:1:6,69:1:6,90:1:6,60:2:6,138:2:6,216:2:6", 3, 4.5, 1, "tentacles, jumps"),
    "fight": ("football", 4, "20:10:40,65:1:8,90:1:8,110:1:8,140:2:12", 1, 2.5, 0, "football field: blows"),
    "pull": ("thug", 4, "4:800:114,60:40:30", .9, 2.2, 0, "web an enemy, pull it up"),
    "pulls": ("street", 5, "4:10:20,36:800:80,91:40:20,99:800:6,121:2:11,129:800:92,196:40:20,226:1:5,237:1:5,248:1:5,259:2:13,274:800:91,340:40:20,344:800:6", 1, 4.5, 0, "jump, web and pull enemies"),
}


def host(name, secs, *args, codes=None, arm9="1", refresh=None):
    os.makedirs(OUT, exist_ok=True)
    sav, copy = ROM[:-4] + ".sav", os.path.join(OUT, name + ".sav")
    cmd = [HOST, ROM, "--secs", str(secs), "--out", os.path.join(OUT, name), *args]
    if os.path.exists(sav):
        shutil.copyfile(sav, copy)
        cmd += ["--save", copy]
    if codes:
        cmd += ["--codes", codes]
    env = dict(os.environ, REFRESH=refresh or ("0" if codes else "1"), ARM9X=arm9, REP=str(secs))
    text = subprocess.run(cmd, env=env, capture_output=True, text=True).stdout
    if os.path.exists(copy):
        os.remove(copy)
    return text


def state(name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        src, secs, keys, *level = STATES[name]
        codes = path + ".txt" if level else None
        if level:
            with open(codes, "w") as f:
                f.write(f"{LEVEL} {level[0]:08X}\n")
        host("make_" + name, secs, *(["--state-in", state(src)] if src else []), "--keys", keys, "--state-out", path,
             codes=codes, refresh="1")
        if level:
            os.remove(codes)
    return path


def stats(text):
    m = re.search(r"images ([\d.]+) a second, that change ([\d.]+), at 120 Hz (\d+)%", text)
    return m.groups() if m else ("?", "?", "?")


def scene(name):
    st, secs, keys, t0, t1, screen, what = SCENES[name]
    res = {}
    for ver, codes, arm9 in (("o", None, "1"), ("x", CODES, "4")):
        tag, raw = name + ver, os.path.join(OUT, name + ver + ".raw")
        text = host(tag, secs, "--state-in", state(st), "--gkeys", keys, "--watch", STEPS,
                    "--raw", raw, "--raw0", str(t0), "--raw1", str(t1), codes=codes, arm9=arm9)
        rows = [ln.split() for ln in text.splitlines() if ln.startswith("W ")]
        pics = np.fromfile(raw, dtype=[("t", "<f8"), ("k", "<u4"), ("s", "<u4", (2, 192, 256))])["s"][:, screen]
        os.remove(raw)
        rgb = np.stack([pics >> 16 & 255, pics >> 8 & 255, pics & 255], -1).astype("i2")
        res[ver] = ((int(rows[-1][3]) - int(rows[0][3])) / secs, stats(text), rgb)
    (so, io, o), (sx, ix, x) = res["o"], res["x"]
    near = lambda f: min(int((f != g).any(-1).sum()) for g in o)     # noqa: E731
    par = min((0, 1), key=lambda p: sum(near(f) for f in x[p::2][5:12]))
    whole = x[par::2]
    px = [near(f) for f in whole[2:-2]]
    dist = lambda a, b: float(np.abs(a - b).mean())     # noqa: E731
    half = [(dist(x[i - 1], x[i]), dist(x[i], x[i + 1]), dist(x[i - 1], x[i + 1]))
            for i in range(par + 1, len(x) - 1, 2)]
    ratio = np.mean([(a + b) / 2 / max(c, 1e-6) for a, b, c in half])
    out = sum(c > .05 and max(a, b) > 1.02 * c for a, b, c in half)
    return (f"| {name}: {what} | {so:.1f} / {sx:.1f} | {io[1]} / {ix[1]} | {ix[2]} % | "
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
    print("| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Whole | Halfway |")
    print("|---|---|---|---|---|---|")
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
        for r in pool.map(scene, names):
            print(r)


if __name__ == "__main__":
    main()
