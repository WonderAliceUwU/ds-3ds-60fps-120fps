"""Mario Kart DS in WideMelon 120's core: makes the states and runs the versions. Used by the other scripts.

HOST=<host binary>. States go to out/mkds120/st, made with the codes off from the player's own save.
"""
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
OUT = os.path.join(ROOT, "out/mkds120")
ROM, SAVE = (os.path.join(ROOT, "roms/Mario Kart DS" + x) for x in (".nds", ".sav"))
CODES = os.path.join(ROOT, "games/mkds120/codes.txt")
HOST = os.environ.get("HOST", "")
KEY = dict(A=1, B=2, SELECT=4, START=8, RIGHT=0x10, LEFT=0x20, UP=0x40, DOWN=0x80, R=0x100, L=0x200, X=0x400, Y=0x800)
COURSE = dict(yoshi_gc=1, mario_sfc=10, luigi_mansion=18, delfino=28, donut_sfc=35, koopa_agb=12, choco_64=36, babypark=9,
              peach_agb=13, noko_sfc=15, frappe_64=16, momo_64=11, luigi_gc=14, luigi_agb=37, bridge_gc=38, choco2_sfc=39,
              sky_agb=40, banshee_64=23, figure8=20, yoshi_falls=22, cheep=31, desert=27, dk_pass=30, clock=17,
              mario_circuit=25, airship=19, wario=34, peach_gardens=26, bowser=32, rainbow=29, waluigi=33, shroom=24)
VERSIONS = {"original": ("1", "4", False), "original x1": ("1", "1", False), "120": ("0", "4", True),
            "120 x2": ("0", "2", True), "120 x1": ("0", "1", True), "120 auto": ("0", "0", True), "codes, no 120 Hz": ("1", "4", True)}


def keys(s):
    """"start KEY+KEY length, ..." in seconds -> the host's format"""
    out = []
    for item in filter(None, (x.strip() for x in s.split(","))):
        t, k, n = item.split()
        out.append(f"{float(t):.4f}:{sum(KEY[a] for a in k.split('+')):x}:{float(n):.4f}")
    return ",".join(out)


def host(version, secs, *opts, k="", binary=None, codes=None, env=None):
    refresh, arm9, on = VERSIONS[version]
    cmd = [binary or HOST, ROM, "--secs", f"{secs:.4f}", *opts]
    if k:
        cmd += ["--keys", keys(k)]
    if on or codes:
        cmd += ["--codes", codes or CODES]
    e = {**os.environ, "REFRESH": refresh, "ARM9X": arm9, "REP": f"{secs - .02:.4f}", **(env or {})}
    r = subprocess.run(cmd, env=e, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"host failed: {r.stderr[-300:]}")
    return r.stdout


def rates(text):
    m = re.search(r"that change ([\d.]+), at 120 Hz (\d+)", text)
    return (float(m[1]), int(m[2])) if m else (0, 0)


def poke(name, *words):
    p = os.path.join(OUT, "st", name + ".poke")
    open(p, "w").write("".join(f"{a:08X} {v:08X}\n" for a, v in words))
    return p


MENU = "8 START .1, 10 A .1, 13 A .1, 16 A .1, 19 A .1"     # to the choice of cup, 50cc, Mario


MODES = {"ta": (1, 40), "vs": (2, 55), "battle": (3, 54), "mission": (4, 31)}  # place in the menu, seconds to the race


def state(name):
    """menu, then "gp <course>[-<cc>[-<character>-<kart>]]": that course as the first race of the Mushroom Cup, after its random seed (taken from the clock when
    the race is built, so before that every run is another race) and about 3 s before the start"""
    os.makedirs(os.path.join(OUT, "st"), exist_ok=True)
    path = os.path.join(OUT, "st", name.replace(" ", "_") + ".mln")
    if os.path.exists(path):
        return path
    if name.startswith("menu"):
        down = {"": 0, "50": 0, "100": 1, "150": 2}[name[4:]]
        k = MENU.replace(", 16 A", "".join(f", {14.6 + .4 * i:.1f} DOWN .1" for i in range(down)) + ", 16.4 A")
        host("original x1", 22.5, "--save", SAVE, "--state-out", path, k=k if down else MENU)
    elif name.startswith("gp "):
        course, cc, who, kart = (name[3:].split("-") + [""] * 3)[:4]
        words = [(0x023CDEC0, COURSE[course])]
        words += [(0x023CDF28, int(who)), (0x023CDF2C, int(kart))] if who else []
        host("original x1", 24, "--state-in", state("menu" + ("" if cc == "50" else cc)), "--state-out", path,
             k=".5 A .1, 2.5 A .1, 7.5 A .1, 10.5 A .1", codes=poke(name.replace(" ", "_"), *words))
    elif name in MODES:
        down, secs = MODES[name]
        k = ["8 START .1", "10 A .1"] + [f"{13 + .5 * i} DOWN .1" for i in range(down)]
        k += [f"{16 + 3 * i} A .1" for i in range(12) if 16 + 3 * i < secs - 1]
        host("original x1", secs, "--save", SAVE, "--state-out", path, k=", ".join(k))
    return path


def each(f, items, n=4):
    with ThreadPoolExecutor(n) as ex:
        return list(ex.map(f, items))
