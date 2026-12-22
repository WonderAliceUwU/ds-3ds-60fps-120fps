"""Same scenes, same keys, real time in WideMelon 120's core (widemelon-120/tools/host): original, 60 and 120.

    HOST=<host binary> .venv/bin/python games/fof120/notes/host_scenes.py [scene ...]

Needs out/fof120/full.sav: the player's save (profile 1 finished, the other two empty). Without it the
Free Play scenes cannot be reached. The script goes through the menus with keys and leaves melonDS
states, saved without cheats, in OUT (default out/fof120/), then runs each scene:
  original  REFRESH=1 ARM9X=1, no codes
  60        REFRESH=1 ARM9X=2, games/fof/codes.txt
  120       REFRESH=0 (as the game asks: register 0x04FFFA80) ARM9X=4, games/fof120/codes.txt
  120@60    REFRESH=1 ARM9X=2, games/fof120/codes.txt: the 120 fps codes where 120 Hz is not available
Prints different images a second, share of images at 120 Hz, distance between
the first and the last position, and the worst difference with the original at the same time. For fights,
the time and size of every loss of health of the two enemies.
"""
import collections
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Spider-Man Friend or Foe.nds")
SAVE = os.path.join(ROOT, "out", "fof120", "full.sav")
OUT = os.environ.get("OUT") or os.path.join(ROOT, "out", "fof120")
HOST = os.environ.get("HOST") or sys.exit("set HOST to the host binary of widemelon-120/tools/host")


def skip(n, first=1):  # A and START in turns, once a second: dialogs and videos
    return ",".join(f"{first + i}:{9 if i % 2 else 1:X}:0.1" for i in range(n))


# keys: "time:MASK:duration" (s). A 1, B 2 (jump), START 8, RIGHT 10, LEFT 20, UP 40, DOWN 80, Y 800 (punch)
FREE = "0.5:1:0.1,3:1:0.1,11:80:0.1,12:1:0.1,16:1:0.1,20:1:0.1"
STATES = {  # name: (from, seconds, keys)
    "title": (None, 40, "36:80008060:0.2"),
    "menu": ("title", 9.5, "3:1:0.1"),
    "new": ("menu", 60, "0.5:10:0.1,1.5:1:0.1,5:1:0.1,9:1:0.1," + skip(25, 13)),  # new game, profile 2
    "new2": ("new", 50, skip(40)),
    "new3": ("new2", 50, skip(45)),
    "park": ("new3", 53, skip(46)),
    "park0": ("park", 2, "0.3:1:0.1"),                          # first level, 3D in one screen
    "wall": ("park0", 20, "0.2:10:12,12.2:40:7.5"),             # at the foot of a wall to climb
    "boss": ("title", 18.5, "0.5:1:0.1,3:1:0.1,6:80:0.1,7:1:0.1,10:1:0.1,13:1:0.1"),
    "fp": ("title", 45, FREE + ",24:1:0.1"),                    # Free Play level 1, 3D in both screens
    "street": ("fp", 24.6, "0.3:20:6,6:80:6,12:10:12"),         # next to two enemies
    "Lf": ("title", 40, FREE + ",23.5:10:0.1,24.1:10:0.1,24.7:10:0.1,25.3:10:0.1,26.5:1:0.1"),  # level 5
}
PUNCH = ",".join(f"{0.45 + 0.4 * i:.2f}:800:0.1" for i in range(11))  # the codes are fully in after two VBlanks
HERO_PARK, HERO_CITY, HERO_LF = 0x021A1D18, 0x02183780, 0x021A1028
SCENES = {  # name: (state, seconds, keys, actor, watched HP addresses, what)
    "walk": ("park0", 3, "0.2:10:1.5", HERO_PARK, (), "walk right 1.5 s and stop"),
    "jump": ("park0", 2, "0.2:2:0.12", HERO_PARK, (), "jump on the spot"),
    "climb": ("wall", 5, "0.2:2:0.17,0.2:40:5,1.9:2:0.17,3.5:2:0.17", HERO_PARK, (), "jump on a wall, climb it"),
    "level5": ("Lf", 3, "0.2:80:1.5,2:2:0.12", HERO_LF, (), "another level: walk down against a car, jump"),
    "city": ("fp", 5, "0.3:20:2,2.6:2:0.12", HERO_CITY, (), "3D in both screens: walk left, stop, jump"),
    "fight": ("street", 5, PUNCH, HERO_CITY, (0x022438FC, 0x02215CC4), "punch every 0.4 s, two enemies"),
    "fall": ("boss", 2, "0.2:80:1.2", 0x0218796C, (), "boss level (3D in both screens): run off the edge and fall"),
}
RUNS = {"original": ("1", "1", None), "60": ("1", "2", "games/fof/codes.txt"),
        "120": ("0", "4", "games/fof120/codes.txt"), "120@60": ("1", "2", "games/fof120/codes.txt")}


def host(secs, keys, state_in=None, state_out=None, run="original", watch=()):
    refresh, arm9x, codes = RUNS[run]
    cmd = [HOST, ROM, "--save", SAVE, "--secs", str(secs), "--keys", keys]
    if state_in:
        cmd += ["--state-in", state_in]
    if state_out:
        cmd += ["--state-out", state_out]
    if codes:
        cmd += ["--codes", os.path.join(ROOT, codes)]
    if watch:
        cmd += ["--watch", ",".join(watch)]
    env = dict(os.environ, REFRESH=refresh, ARM9X=arm9x, REP=str(secs))
    return subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=ROOT).stdout


def state(name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        src, secs, keys = STATES[name]
        host(secs, keys, state(src) if src else None, path)
    return path


def parse(text):
    w, stats = collections.defaultdict(list), (0, 0, 0)
    for line in text.splitlines():
        p = line.split()
        if p[:1] == ["W"]:
            w[int(p[2], 16)].append((float(p[1]), int(p[3])))
        elif p[:1] == ["t"]:  # "t T images N a second, that change C, at 120 Hz P%"
            stats = (float(p[3]), float(p[8].rstrip(",")), float(p[12].rstrip("%")))
    return w, stats


def at(series, t):
    v = series[0][1]
    for tt, x in series:
        if tt > t + 1e-9:
            break
        v = x
    return v


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(SCENES)
    print("| Scene | Version | Different images/s | At 120 Hz | Distance (units) | Highest | Worst difference |")
    print("|---|---|---|---|---|---|---|")
    fights = []
    for name in names:
        st, secs, keys, actor, hps, _ = SCENES[name]
        pos = [actor + o for o in (0x2C, 0x30, 0x34)]
        path = state(st)
        with ThreadPoolExecutor(2) as pool:
            res = dict(zip(RUNS, pool.map(lambda r: parse(host(
                secs, keys, path, None, r, [f"{a:08X}" for a in (*pos, *hps)])), RUNS)))
        o = res["original"][0]
        for ver, (w, stats) in res.items():
            p = lambda s, t: [at(s[a], t) / 4096 for a in pos]
            start, end = p(w, 0), p(w, secs)
            high = max(v for _, v in w[pos[1]]) / 4096 - start[1]
            worst = max(math.dist(p(w, i / 60), p(o, i / 60)) for i in range(int(secs * 60)))
            print(f"| {name if ver == 'original' else ''} | {ver} | {stats[1]:.1f} | {stats[2]:.0f} % | "
                  f"{math.dist((start[0], start[2]), (end[0], end[2])):.2f} | {high:.2f} | "
                  f"{'—' if ver == 'original' else f'{worst:.2f}'} |")
            for i, a in enumerate(hps):
                s = w[a]
                fights.append(f"- {name}, {ver}, enemy {i + 1}: " + ", ".join(
                    f"{t:.2f} s {(v - u) // 4096}" for (_, u), (t, v) in zip(s, s[1:]) if v < u))
    print("\nHealth lost (time, amount):")
    print("\n".join(fights))
    print()
    for name in names:
        print(f"- {name}: {SCENES[name][5]}")


if __name__ == "__main__":
    main()
