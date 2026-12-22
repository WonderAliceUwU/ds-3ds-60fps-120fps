"""The same scenes with the same keys at the same emulated times in WideMelon 120's core (widemelon-120/tools/host):
original at 30, the 60 fps codes and the 120 fps codes.

    HOST=<host binary> ROM=<Platinum (USA) .nds> SAVES=<folder> .venv/bin/python games/plat120/notes/host_scenes.py [scene ...]

SAVES holds twinleaf.sav (Twinleaf Town, free, running shoes), lake.sav (Lake Verity, by the water and the tall
grass) and, only for the LATE scenes, badges8.sav (8 badges, saved in Victory Road two tiles to the right of its exit to
the League): raw 512 KB battery files. States are made from them with cheats off, in out/plat120/.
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
    # from here on, PLACES (made states)
    "stairs": ("r213", 4, "0.2:80:1.6,2:40:1.6", "outdoor stairs down and up"),
    "stairs run": ("r213", 4, "0.2:82:1.2,1.8:42:1.2", "the same stairs, running"),
    "bike": ("jubbike", 5, "0.2:10:0.8,1.2:20:0.8,2.2:80:0.3,2.8:40:0.3", "bicycle, slow gear, with turns"),
    "bike fast": ("jubbike4", 5, "0.2:10:0.8,1.2:20:0.8,2.2:80:0.3,2.8:40:0.3", "bicycle, fast gear, with turns"),
    "cycling road": ("r206", 5, "0.2:80:1.5,2.4:40:2", "bicycle down a long slope and back up"),
    "mud up slow": ("mud", 4, "0.2:40:1.5", "bicycle, slow gear, against a mud slope: slides back"),
    "mud up fast": ("mud4", 4, "0.2:40:1.5", "bicycle, fast gear, up a mud slope"),
    "surf": ("surf", 5, "0.2:80:0.8,1.3:40:0.4,2:80:0.05,2.4:40:0.5", "surf with turns"),
    "surf end": ("surf", 5, "0.2:40:2.5", "surf to the beach and step ashore"),
    "snow": ("snow", 5, "0.2:20:2,2.4:80:1,3.6:12:1", "deep snow in a blizzard, last part running"),
    "rain": ("rain", 4, "0.2:80:1,1.4:12:1", "rain"),
    "sand": ("sand", 4, "0.2:80:1,1.4:12:1", "sandstorm"),
    "ash": ("ash", 4, "0.2:80:1,1.4:12:1", "falling ash"),
    "fog": ("fog", 4, "0.2:80:1,1.4:12:1", "fog"),
    # LATE (made states of an advanced save)
    "ice": ("ice", 7, "0.2:40:0.2,2:20:0.2,4:80:0.2", "slide on ice"),
    "deep mud": ("deep mud", 8, "0.2:10:0.4," + ",".join(f"{1 + i * .3:.1f}:{(20, 10)[i % 2]}:0.1" for i in range(14)) + ",5.4:40:1,6.6:10:1", "deep mud: sink, struggle, get out"),
    "ramp": ("ramp", 5, "0.2:10:2,3:20:1", "bicycle, fast gear, jump off a ramp"),
    "narrow": ("narrow", 6, "0.2:40:2,3:80:2", "bicycle, over and under a narrow bridge"),
    "tall grass": ("tall grass", 4, "0.2:40:0.8,1.2:22:1.2,2.6:80:0.6", "very tall grass, walking and running"),
    "waterfall": ("waterfall", 14, "0.2:40:0.9," + ",".join(f"{2 + i * .8:.1f}:1:0.1" for i in range(5)) + ",10:80:2", "climb a waterfall and fall back down"),
    "climb": ("climb", 14, "0.2:40:0.2," + ",".join(f"{1 + i * .8:.1f}:1:0.1" for i in range(5)) + ",10:40:1", "climb a rock wall"),
    "lifts": ("lifts", 6, "0.2:40:1.25,1.7:20:0.45", "step on a lift and ride it"),
    "gears": ("gears", 5, "0.2:20:1,1.4:80:0.6,2.2:12:0.6", "a hall with moving gears"),
    "water gym": ("water gym", 7, "0.2:10:0.6", "press a floor button that moves the water"),
    "slides": ("slides", 6, "0.2:10:1,2:40:0.5,3:20:0.8", "arrow floor that carries the player"),
    "sunyshore": ("sunyshore2", 6, "0.2:40:0.3,0.8:12:0.88,2:42:1,3.4:22:0.8", "Sunyshore"),
}
# States nobody saved: the game itself loads the map (as if a door led there) at a tile we choose, with the
# twinleaf save's flags. (map header, x, z, facing: 0 up 1 down 2 left 3 right, 0 on foot 1 bicycle 2 surfing, gear)
PLACES = {
    "r213": (373, 690, 804, 0, 0, 0), 
    "jubbike": (3, 160, 758, 0, 1, 0), "jubbike4": (3, 160, 758, 0, 1, 1), "r206": (350, 305, 584, 0, 1, 1),
    "mud": (406, 780, 342, 0, 1, 0), "mud4": (406, 780, 342, 0, 1, 1), "surf": (391, 176, 878, 0, 2, 0),
    "snow": (385, 310, 299, 0, 0, 0), "rain": (382, 612, 594, 0, 0, 0), "sand": (406, 776, 354, 0, 0, 0),
    # large cities
    "hearthome": (86, 477, 700, 0, 0, 0), "veilstone": (132, 712, 605, 0, 0, 0), "sunyshore": (150, 850, 770, 0, 0, 0),
    "canalave": (33, 56, 742, 0, 0, 0), "jubilife": (3, 160, 757, 0, 0, 0), "pastoria": (120, 603, 830, 0, 0, 0),
    "oreburgh": (45, 285, 755, 0, 0, 0), "eterna": (65, 326, 532, 0, 0, 0),
    "ash": (403, 750, 300, 0, 0, 0), "fog": (363, 560, 531, 0, 0, 0),
    "trainer": (343, 172, 816, 0, 0, 0), "poketch": (343, 176, 803, 0, 0, 0),
}
# The same, with the flags, party and bag of an advanced save (badges8.sav: 8 badges, saved two tiles away from an exit).
LATE = {
    "sunyshore2": (150, 850, 770, 1, 0, 0), "jubilife2": (3, 160, 757, 0, 0, 0), "hearthome2": (86, 477, 700, 0, 0, 0),
    "veilstone2": (132, 712, 605, 0, 0, 0),
    "ice": (167, 19, 15, 0, 0, 0), "deep mud": (504, 54, 50, 0, 0, 0), "waterfall": (246, 24, 14, 0, 2, 0),
    "climb": (244, 38, 37, 0, 0, 0), "ramp": (285, 6, 10, 3, 1, 1), "narrow": (383, 350, 409, 0, 1, 1),
    "tall grass": (362, 564, 576, 0, 0, 0), "lifts": (35, 21, 19, 0, 0, 0), "gears": (155, 14, 16, 0, 0, 0),
    "water gym": (122, 7, 24, 0, 0, 0), "slides": (205, 15, 22, 0, 0, 0),
}
POKETCH = [(0x0227F2D8, 0x01001903)] + [(0x0227F2DC + 4 * i, 0x01010101) for i in range(6)]  # on, with its 25 apps
WARP, SHOES, AVATAR = 0x022BB8CC, 0x0227F484, 0x0227F488  # door destination being used, gear | shoes, on foot...
MOVES = {
    "door": ("twinleaf", 9, "0.2:20:1.6,2.2:80:1.95,4.4:10:0.75,5.5:40:1.0", 0, "walk to a house and enter"),
    "exit": ("house", 5, "0.3:80:0.4", 0, "leave the house (the step out is the game's)"),
    "talk": ("twinleaf", 3, "0.2:20:0.3,0.70:1:0.1", 1, "read the sign while a wandering character is half way through a step"),
    "trainer": ("trainer", 14, "0.2:20:2", 0, "walk into a trainer's line of sight: he comes, talks, battle"),
    "trainer (he)": ("trainer", 14, "0.2:20:2", 1, "the same, the trainer"),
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


def place(name, path):
    """Enter a house in Twinleaf and change where the door leads while the screen is black."""
    mapid, x, z, face, avatar, gear = (LATE.get(name) or PLACES[name])
    late = name in LATE
    pre, tmp = os.path.join(OUT, "exit.mln" if late else "door.mln"), path[:-4]
    if late and not os.path.exists(pre):
        host(0.89, "0.2:20:0.9", "--state-in", state("badges8"), "--state-out", pre)
    if not os.path.exists(pre):
        st, _, keys = ROUTES["house"]
        host(6.3, keys, "--state-in", state(st), "--state-out", pre)

    def step(secs, src, dst, pokes):
        with open(tmp + ".poke", "w") as f:
            f.writelines(f"{a:08X} {v:08X}\n" for a, v in pokes)
        host(secs, "99:1:1", "--state-in", src, "--state-out", dst, "--codes", tmp + ".poke")

    step(0.63, pre, tmp + ".1", [(WARP + 4 * i, v) for i, v in enumerate((mapid, 0xFFFFFFFF, x, z, face))]
         + [(SHOES, 0x10000 | gear), (AVATAR, avatar)])
    step(0.3, tmp + ".1", tmp + ".2", [(AVATAR, avatar)] + POKETCH * (name == "poketch"))
    # (the map change turns surfing into walking, and the Poketch must not appear before the old map is gone)
    host(8, "99:1:1", "--state-in", tmp + ".2", "--state-out", path)
    for ext in (".1", ".2", ".poke"):
        os.remove(tmp + ext)


def state(name):
    path = os.path.join(OUT, name + ".mln")
    if not os.path.exists(path):
        if name in PLACES or name in LATE:
            place(name, path)
        elif name in ROUTES:
            st, secs, keys = ROUTES[name]
            host(secs, keys, "--state-in", state(st), "--state-out", path)
        else:
            boot = BOOT + ",19:2:0.1,21:2:0.1" if name == "badges8" else BOOT  # closes the journal
            host(25, boot, "--save", os.path.join(SAVES, name + ".sav"), "--state-out", path)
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
    state("twinleaf")
    list(concurrent.futures.ThreadPoolExecutor(4).map(state, sorted({SCENES[n][0] for n in names} - {"ledge", "door"})))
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
