"""Real-time scenes in WideMelon 120's core (widemelon-120/tools/host): original at 30, the 60 fps
code and the 120 fps code, same keys at the same emulated times.

    HOST=<path to the built host binary> .venv/bin/python games/wos120/notes/host_scenes.py [scene ...]

No bench states needed: the script boots the ROM, goes through the menus and the opening comic with
keys (new profile 1, ~76 s of console time) and saves melonDS states in out/wos120/ (with cheats
off, the hero standing still), then runs each scene three times:
  original  REFRESH=1 ARM9X=1, no codes
  60 fps    REFRESH=1 ARM9X=2, games/wos/codes.txt
  120 fps   REFRESH=0 (as the game asks: register 0x04FFFA80) ARM9X=4, games/wos120/codes.txt
and prints, per scene: game steps a second (global counter G), different images a second, the share
of frames at 120 Hz, and the worst difference of the hero's x and y against the original at the same
time (as a fraction of the original's range of movement in the scene).
Hero in these states: 0x022A4D9C (x +0x148, y +0x14C), action state 0x022A6110.
"""
import collections
import os
import subprocess
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Spider-Man - Web of Shadows.nds")
OUT = os.path.join(ROOT, "out", "wos120")
HOST = os.environ.get("HOST") or sys.exit("set HOST to the host binary of widemelon-120/tools/host")
G, X, Y, ST = "02296248", "022A4EE4", "022A4EE8", "022A6110"
BOOT_KEYS = "16:8:0.2,18:1:0.2,20:1:0.2"          # START at the title, A on profile 1, A on Start Game
# keys: "time:MASK:duration" (s). Masks: A 1, B 2, START 8, RIGHT 10, LEFT 20, UP 40
STATES = {  # name: (from, seconds, keys)
    "nav": (None, 76, BOOT_KEYS),                  # tutorial start, "Press + to move"
    "swing": ("nav", 7.5, "0.1:10:2.5,3:12:0.2,4:10:2"),  # walked, jumped; "Press B in the air to Web Swing"
}
SCENES = {  # name: (state, seconds, keys, what)
    "walk": ("nav", 3, "0.5:10:1.5", "walk right to the tutorial wall"),
    "jump": ("nav", 4, "0.07:10:0.6,0.73:20:0.27,1.03:12:0.17,1.2:10:1.0",
             "run, stop, standing jump with air control onto the ledge, fall off"),
    "zip": ("nav", 5, "0.1:10:1.6,2:2:0.07,2.15:51:2.5",
            "short jump at the wall, hold RIGHT+UP+A: shoot web, web zip, wall, climb, fall"),
    "swing": ("swing", 5, "0.2:10:6,0.5:2:0.15,0.9:2:2.5", "run, jump, hold B: web swing"),
}
RUNS = {"original": ("1", "1", None), "60": ("1", "2", "games/wos/codes.txt"),
        "120": ("0", "4", "games/wos120/codes.txt")}


def host(secs, keys, state_in=None, state_out=None, refresh="1", arm9x="1", codes=None, watch=()):
    cmd = [HOST, ROM, "--secs", str(secs), "--keys", keys]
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
    w, stats = collections.defaultdict(list), None
    for line in text.splitlines():
        p = line.split()
        if p[:1] == ["W"]:
            w[p[2]].append((float(p[1]), int(p[3])))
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
    print("| Scene | Version | Game steps/s | Different images/s | At 120 Hz | x vs original | y vs original |")
    print("|---|---|---|---|---|---|---|")
    for name in names:
        st, secs, keys, what = SCENES[name]
        res = {}
        for ver, (refresh, arm9x, codes) in RUNS.items():
            res[ver] = parse(host(secs, keys, state(st), None, refresh, arm9x, codes, (X, Y, ST, G)))
        o = res["original"][0]
        for ver, (w, stats) in res.items():
            g = w[G]
            row = [name if ver == "original" else "", ver, f"{(g[-1][1] - g[0][1]) / secs:.1f}",
                   f"{stats[1]:.1f}", f"{stats[2]:.0f} %"]
            for a in (X, Y):
                b0, o0 = w[a][0][1], o[a][0][1]
                rng = max(abs(v - o0) for _, v in o[a]) or 1
                worst, t = 0.0, 0.0
                while t < secs:
                    worst = max(worst, abs((at(w[a], t) - b0) - (at(o[a], t) - o0)) / rng)
                    t += 1 / 60
                still = rng < 4096  # did not move in the original (y while walking)
                row.append("—" if ver == "original" or still else f"{worst * 100:.1f} %")
            print("| " + " | ".join(row) + " |")
    print()
    for name in names:
        print(f"- {name}: {SCENES[name][3]}")


if __name__ == "__main__":
    main()
