"""The same scenes with the same keys at the same emulated times in WideMelon 120's core (widemelon-120/tools/host):
original at 30, the 60 fps codes and the 120 fps codes.

    HOST=<host binary> ROM=<Platinum (USA) .nds> SAVES=<folder> .venv/bin/python games/plat120/notes/host_scenes.py [scene ...]

SAVES holds twinleaf.sav (Twinleaf Town, free, running shoes) and lake.sav (Lake Verity, by the water and the
tall grass), both raw 512 KB battery files. States are made from them with cheats off, in out/plat120/.
`moves <scene ...>` prints instead every stretch of movement of the player (or of the character NPC) with its times:
for warps and events (MOVES), where positions jump.
  original  REFRESH=1 ARM9X=1, no codes
  60        REFRESH=1 ARM9X=2, games/plat/codes.txt without the optional extras
  120       REFRESH=0 (as the game asks: register 0x04FFFA80) ARM9X=4, games/plat120/codes.txt, same
Prints, per scene: where the player ends and when it gets there (against the original), the worst distance to the
original at the same time (x, y or z, in tiles, and the delay in ms that explains it best), different images a second
in the busiest half second, and the share of time at 120 Hz. PLAYER is the first map object: position (fx32, 0x10000 = 1 tile) at +0x70.
"""
import collections
import concurrent.futures
import os
import subprocess
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from codes import is_optional, read_groups  # noqa: E402

HOST, ROM, SAVES = (os.environ.get(k) or sys.exit(f"set {k}") for k in ("HOST", "ROM", "SAVES"))
OUT = os.path.join(ROOT, "out", "plat120")
PLAYER = 0x022A19E0
XYZ = [f"{PLAYER + 0x70 + 4 * i:08X}" for i in range(3)]
BOOT = ",".join(f"{t}:1:0.1" for t in (9, 11, 13, 15, 17))  # title, CONTINUE
# keys "time:MASK:seconds". A 1, B 2, SELECT 4, START 8, RIGHT 10, LEFT 20, UP 40, DOWN 80, X 400
SCENES = {
    "walk": ("twinleaf", 5, "0.2:20:1.6,2.2:80:1.6", "walk left, then down"),
    "run": ("twinleaf", 5, "0.2:22:1.2,1.8:82:1.2,3.4:42:1.2", "run left, down, up (B held)"),
    "turns": ("twinleaf", 5, "0.2:20:0.05,0.8:80:0.05,1.4:10:0.05,2:40:0.05,2.6:80:0.3,3.2:40:0.6", "short taps: turn in place, then one step"),
    "ledge": ("ledge", 3, "0.3:80:0.55", "hop down a ledge"),
    "lake": ("lake", 5, "0.2:10:1,1.5:80:1,2.8:20:1", "walk through the lake's grass"),
}
MOVES = {
    "door": ("twinleaf", 9, "0.2:20:1.6,2.2:80:1.95,4.4:10:0.75,5.5:40:1.0", 0, "walk to a house and enter"),
    "exit": ("house", 5, "0.3:80:0.4", 0, "leave the house (the step out is the game's)"),
    "talk": ("twinleaf", 3, "0.2:20:0.3,0.70:1:0.1", 1, "read the sign while a wandering character is half way through a step"),
}
# states reached by walking from another one: (from, seconds, keys)
ROUTES = {
    "r201": ("lake", 10.35, "0.2:82:6,6.4:12:4"),
    "ledge": ("r201", 6.05, "0.1:12:2.7,3:42:0.6,3.8:22:1.6"),
    "house": ("twinleaf", 9.05, "0.2:20:1.6,2.2:80:1.95,4.4:10:0.75,5.5:40:1.0"),
}
MADE = set()
RUNS = {"original": ("1", "1", None), "60": ("1", "2", "plat"), "120": ("0", "4", "plat120")}


def host(secs, keys, *args, refresh="1", arm9x="1"):
    env = dict(os.environ, REFRESH=refresh, ARM9X=arm9x, REP="0.5")
    return subprocess.run([HOST, ROM, "--secs", str(secs), "--keys", keys, *args],
                          env=env, capture_output=True, text=True).stdout


def state(name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        if name in ROUTES:
            st, secs, keys = ROUTES[name]
            host(secs, keys, "--state-in", state(st), "--state-out", path)
        else:
            host(25, BOOT, "--save", os.path.join(SAVES, name + ".sav"), "--state-out", path)
    return path


def codes(game):
    """codes.txt without the optional extras, as a file for the host (made once: main calls it before the runs)."""
    path = os.path.join(OUT, game + ".txt")
    if game in MADE:
        return path
    MADE.add(game)
    with open(path, "w") as f:
        for title, cs in read_groups(os.path.join(ROOT, "games", game, "codes.txt")):
            if not is_optional(title):
                f.writelines(f"{a:08X} {v:08X}\n" for a, v in cs)
    return path


def run(ver, st, secs, keys, watch=(), extra=()):
    refresh, arm9x, game = RUNS[ver]
    args = ["--state-in", state(st), *extra]
    if watch:
        args += ["--watch", ",".join(watch)]
    if game:
        args += ["--codes", codes(game)]
    w, stats = collections.defaultdict(list), []
    for line in host(secs, keys, *args, refresh=refresh, arm9x=arm9x).splitlines():
        p = line.split()
        if p[:1] == ["W"]:
            w[p[2]].append((float(p[1]), int(p[3])))
        elif p[:1] == ["t"]:  # "t T images N a second, that change C, at 120 Hz P%"
            stats.append((float(p[8].rstrip(",")), float(p[12].rstrip("%"))))
    return w, (max(s[0] for s in stats), sum(s[1] for s in stats) / len(stats))


def at(series, t):
    v = series[0][1]
    for tt, x in series:
        if tt > t + 1e-9:
            break
        v = x
    return v


def grid(series, secs, shift=0.0):
    return [at(series, max(0.0, n / 60 + shift)) for n in range(int(secs * 60))]


def worst(a, b):
    return max(abs(x - y) for x, y in zip(a, b)) / 65536


def moves(names):
    for game in ("plat", "plat120"):
        codes(game)
    for name in names:
        st, secs, keys, obj, what = MOVES[name]
        state(st)
        xyz = [f"{PLAYER + 0x128 * obj + 0x70 + 4 * i:08X}" for i in range(3)]
        print(f"{name}: {what}")
        with concurrent.futures.ThreadPoolExecutor(3) as pool:
            runs = list(pool.map(lambda v: run(v, st, secs, keys, xyz)[0], RUNS))
        for ver, w in zip(RUNS, runs):
            pos = [(t[0][0], tuple(round(v / 65536, 2) for _, v in t)) for t in zip(*(w[a] for a in xyz))]
            seg = []
            for (_, p), (t, q) in zip(pos, pos[1:]):
                if p != q:
                    if not seg or t - seg[-1][1] > 0.12:
                        seg.append([t, t, p, q])
                    seg[-1][1], seg[-1][3] = t, q
            print(f"  {ver:8}", "; ".join(f"{a:.2f}-{b:.2f} s {p} -> {q}" for a, b, p, q in seg), flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1:2] == ["moves"]:
        return moves(sys.argv[2:] or list(MOVES))
    print("| Scene | Version | Route (tiles: x, y, z) | Stops at (s) | Worst gap (tiles) | Same, delay removed | Images/s | At 120 Hz |")
    print("|---|---|---|---|---|---|---|---|")
    names = sys.argv[1:] or list(SCENES)
    for st in {SCENES[n][0] for n in names}:
        state(st)
    for game in ("plat", "plat120"):
        codes(game)
    pool = concurrent.futures.ThreadPoolExecutor(4)
    jobs = {(n, v): pool.submit(run, v, *SCENES[n][:3], XYZ) for n in names for v in RUNS}
    for name in names:
        secs, base = SCENES[name][1], None
        for ver in RUNS:
            w, stats = jobs[name, ver].result()
            end = [(w[a][-1][1] - w[a][0][1]) / 65536 for a in XYZ]
            stop = max((t for a in XYZ for (t, v), (_, u) in zip(w[a][1:], w[a]) if v != u), default=0)
            g = {a: grid(w[a], secs) for a in XYZ}
            base = base or g
            gap = max(worst(g[a], base[a]) for a in XYZ)
            best = min((max(worst(grid(w[a], secs, d / 240), base[a]) for a in XYZ), abs(d), d) for d in range(-16, 17))
            print(f"| {name if ver == 'original' else ''} | {ver} | {end[0]:+.2f}, {end[1]:+.2f}, {end[2]:+.2f} | {stop:.2f} | "
                  f"{gap:.2f} | {best[0]:.2f} ({best[2] * 1000 / 240:+.0f} ms) | {stats[0]:.0f} | {stats[1]:.0f} % |", flush=True)
    print()
    for name in sys.argv[1:] or SCENES:
        print(f"- {name}: {SCENES[name][3]}")


if __name__ == "__main__":
    main()
