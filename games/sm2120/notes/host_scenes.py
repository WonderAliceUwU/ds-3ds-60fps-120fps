"""The original and the 120 fps code in WideMelon 120's core on the computer, step by step.

    HOST=<host binary> .venv/bin/python games/sm2120/notes/host_scenes.py [scene ...]          # table
    HOST=<host binary> .venv/bin/python games/sm2120/notes/host_scenes.py --soak [seconds]     # random keys

HOST is widemelon-120/tools/host built with games/usm120/notes/host_steps.diff applied to a copy of its host.cpp. The
diff adds keys and memory dumps by game step instead of by time, and raw frames, so both runs get the same input.
The states are made from power-on with the original game, in out/sm2120/ (the first run takes about a minute more).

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
ROM = os.path.join(ROOT, "roms", "Spiderman 2.nds")
OUT = os.path.join(ROOT, "out", "sm2120")
CODES = os.path.join(ROOT, "games", "sm2120", "codes.txt")
HOST = os.path.abspath(os.environ.get("HOST") or sys.exit("set HOST to the host binary (see the top of this file)"))
STEPS = "0215D6F4"      # game steps

os.environ["GA"] = STEPS

STATES = {  # name: (from, seconds, keys)
    "title": (None, 21, ""),
    "intro": ("title", 54, ",".join(f"{t}:1:0.2" for t in range(1, 41, 4))),
    "street": ("intro", 30, "3:1:0.2,6:1:0.2,9:1:0.2,12:1:0.2,15:1:0.2,20:10:3,25:2:0.5"),
    "crate": ("street", 4, "0.3:10:3"),
    "thugs": ("street", 11.4, "0.3:10:4.2,4.5:1:0.15,5:1:0.15,5.5:1:0.15,6:10:2,6.5:2:0.4,8:10:3,8.5:2:0.1"),
}
SCENES = {  # name: (state, seconds, keys by step, from, to: seconds of pictures compared, 3D screen, what)
    "walk": ("street", 4, "20:20:200", 1, 2, 0, "run left"),
    "jump": ("street", 4, "20:10:60,60:2:20,80:10:60", .7, 1.9, 0, "run and jump"),
    "swing": ("street", 5, "20:10:72,102:10:300,120:2:6,150:2:60", 2.2, 3.4, 0, "web swing"),
    "crate": ("crate", 4, "20:1:9,50:1:9,80:1:9,100:10:100", .5, 2, 0, "break a crate"),
    "fight": ("thugs", 5, "10:10:30,45:1:8,70:1:8,95:1:8,120:200:12,150:2:12,170:1:8,200:1:8", .7, 3, 0, "blows"),
    "web": ("thugs", 5, "10:800:30,60:800:60,130:100:20,170:400:30,210:80:30,240:1:9", .3, 3, 0, "webs and other buttons"),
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
        src, secs, keys = STATES[name]
        host("make_" + name, secs, *(["--state-in", state(src)] if src else []), "--keys", keys, "--state-out", path,
             refresh="1", arm9="2")
    return path


def stats(text):
    m = re.search(r"images ([\d.]+) a second, that change ([\d.]+), at 120 Hz (\d+)%", text)
    return m.groups() if m else ("?", "?", "?")


def scene(name):
    st, secs, keys, t0, t1, screen, what = SCENES[name]
    res = {}
    for ver, codes, arm9 in (("o", None, "2"), ("x", CODES, "4")):     # at x1 the original is late in some fights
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
    if sys.argv[1:2] == ["--soak"]:     # steps also stop in loading: look at those
        secs = int(sys.argv[2]) if len(sys.argv) > 2 else 45
        jobs = [("street", 1, "4"), ("thugs", 2, "4"), ("crate", 3, "2"), ("thugs", 4, "1")]
        for lv in ("street", "crate", "thugs"):
            state(lv)
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
            for r in pool.map(soak, [(*j, secs) for j in jobs]):
                print(r)
        return
    names = sys.argv[1:] or list(SCENES)
    for n in names:
        state(SCENES[n][0])
    print("| Scene | Steps/s, original / 120 | Different images/s | At 120 Hz | Whole | Halfway |")
    print("|---|---|---|---|---|---|")
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
        for r in pool.map(scene, names):
            print(r)


if __name__ == "__main__":
    main()
