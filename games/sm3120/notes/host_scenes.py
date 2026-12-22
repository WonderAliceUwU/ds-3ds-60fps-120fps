"""Real-time scenes in WideMelon 120's core (widemelon-120/tools/host): original at 30, the 60 fps
code and the 120 fps code, same keys at the same emulated times.

    HOST=<path to the built host binary> .venv/bin/python games/sm3120/notes/host_scenes.py [scene ...]

No bench states needed: the script boots the ROM, starts a new game with touches, does the first tutorial
lessons and saves melonDS states in out/sm3120/ (with cheats off, the hero standing still), then runs:
  original   REFRESH=1 ARM9X=1, no codes
  60 fps     REFRESH=1 ARM9X=2, games/sm3/codes.txt
  120 fps    REFRESH=0 (as the game asks: register 0x04FFFA80) ARM9X=4, games/sm3120/codes.txt
  120, no register   REFRESH=1 ARM9X=2, the 120 codes where the display stays at 60: they must run as 60
and prints, per scene: game steps a second (counter 0x02133CB8), different images a second, share of frames
at 120 Hz and, for each value, the total change and the worst difference against the original in % of its
range, after moving the curve by the constant delay (up to 0.15 s) that fits best."""
import collections
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Spider-Man 3.nds")
OUT = os.path.join(ROOT, "out", "sm3120")
HOST = os.path.abspath(os.environ.get("HOST") or sys.exit("set HOST to the host binary of widemelon-120/tools/host"))
G = "02133CB8"
HERO = {"hero x": "0225B570", "hero y": "0225B574"}
THUG = {"thug x": "022D0D30"}


def tap(t, x, y, d=0.1):
    return f"{t:.4f}:{0x80000000 | x << 8 | y:X}:{d:.4f}"


def swipe(t, x0, x1, y, n=8):
    """n touch samples of 1/30 s, from x0 to x1 (the original misses most swipes of 5 or 6)."""
    return ",".join(tap(t + i / 30, round(x0 + (x1 - x0) * i / (n - 1)), y, 1 / 30) for i in range(n))


NEXT = (208, 166)       # "go on" corner of the texts
STATES = {  # name: (from, seconds, keys)
    "walk": (None, 55, ",".join([tap(30, 208, 71, .2), tap(32, 128, 71, .2), tap(38, *NEXT, .3)]
                                + [tap(t, *NEXT) for t in (41, 43, 45, 47, 49)])),
    "web": ("walk", 17, "0.3:40:0.13,0.47:10:3," + ",".join(tap(t, *NEXT) for t in (7, 10, 13))),
    "fight": ("web", 14, ",".join(tap(t + d, 180, 100, .07) for t in (1, 4, 7) for d in (0, .13))),
}
SCENES = {  # name: (state, seconds, keys, values, what)
    "walk": ("walk", 3, "0.5:10:1.5", HERO, "hold RIGHT 1.5 s, stop"),
    "jump": ("walk", 3, "0.5:400:0.5", HERO, "X held: standing jump"),
    "run+jump": ("walk", 4, "0.5:10:1.6,1.0:400:0.1667", HERO, "run right, short jump while running"),
    "swing": ("walk", 4, "0.5:40:0.13,0.667:10:3", HERO, "UP, then RIGHT held: web swing and landing"),
    "fight": ("fight", 4, ",".join(swipe(t, 60, 200, 100) for t in (0.5, 1.0, 1.5)), {**HERO, **THUG},
              "three punches (right swipes) at the first thug"),
}
RUNS = {"original": ("1", "1", None), "60": ("1", "2", "games/sm3/codes.txt"),
        "120": ("0", "4", "games/sm3120/codes.txt"), "120, no register": ("1", "2", "games/sm3120/codes.txt")}


def host(secs, keys, state_in=None, state_out=None, refresh="1", arm9x="1", codes=None, watch=()):
    cmd = [HOST, ROM, "--secs", str(secs), "--keys", keys]
    for flag, val in (("--state-in", state_in), ("--state-out", state_out), ("--watch", ",".join(watch)),
                      ("--codes", codes and os.path.join(ROOT, codes))):
        cmd += [flag, val] if val else []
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


def sample(series, secs):
    """The value every 1/120 s, from its start."""
    out, i = [], 0
    for k in range(int(secs * 120)):
        while i + 1 < len(series) and series[i + 1][0] <= k / 120 + 1e-9:
            i += 1
        out.append(series[i][1] - series[0][1])
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(SCENES)
    for name in names:
        state(SCENES[name][0])

    def run(job):
        name, ver = job
        st, secs, keys, values, _ = SCENES[name]
        refresh, arm9x, codes = RUNS[ver]
        return job, parse(host(secs, keys, state(st), None, refresh, arm9x, codes, [*values.values(), G]))
    with ThreadPoolExecutor(3) as pool:
        res = dict(pool.map(run, [(n, v) for n in names for v in RUNS]))
    print("| Scene | Version | Game steps/s | Different images/s | At 120 Hz | Total change (worst difference) |")
    print("|---|---|---|---|---|---|")
    for name in names:
        _, secs, _, values, _ = SCENES[name]
        for ver in RUNS:
            w, stats = res[name, ver]
            cells = []
            for label, addr in values.items():
                o, p = (sample(res[name, v][0][addr], secs) for v in ("original", ver))
                rng = max(o) - min(o)
                if rng < 64:
                    continue
                err = min(max(abs(a - b) for a, b in zip(o[d:], p)) for d in range(19)) / rng
                peak = max(p, key=abs)
                cells.append(f"{label} {p[-1]}" + (f", peak {peak}" if abs(peak - p[-1]) > 64 else "")
                             + ("" if ver == "original" else f" ({100 * err:.1f} %)"))
            g = w[G]
            print(f"| {name if ver == 'original' else ''} | {ver} | {(g[-1][1] - g[0][1]) / secs:.1f} | {stats[1]:.1f} "
                  f"| {stats[2]:.0f} % | {'; '.join(cells)} |")
    print()
    for name in names:
        print(f"- {name}: {SCENES[name][4]}")


if __name__ == "__main__":
    main()
