"""Open scenes through the game's jump and log the time of every script command, at 30 and then at 120 updates a second.

    python games3ds/aa6/notes/survey.py OUTDIR 30|120 STATE FIRST-LAST[/STEP]|N,N,... [--vb 1500] [--shot]

A rate "30+3" jumps 3 VBlanks later (original against itself). STATE is a title-screen state made with the cheats off. One rate per run (30 = original, 120 = patch). The
player is a bot: A when nothing has happened for 45 VBlanks. One text file per scene in OUTDIR30 and OUTDIR120: VBlank, updates, command,
parameter; the last line is a summary. compare.py reads two such folders.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, "games3ds/aa6/notes")
import kinds
from aa6 import AA6

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("max"); ap.add_argument("state"); ap.add_argument("scenes")
ap.add_argument("--vb", type=int, default=1500)
ap.add_argument("--period", type=int, default=40, help="VBlanks between presses of the bot")
ap.add_argument("--shot", action="store_true")
ap.add_argument("--every", type=int, default=0, help="a picture every N VBlanks: OUTDIR<fps>/pic/<scene>_<n>.png")
ap.add_argument("--gui", type=int, default=0, help="every N VBlanks, note which screens (GUI classes) are open")
ap.add_argument("--secs", type=float, default=1e9)
a = ap.parse_args()
T = sorted(kinds.commands())  # file names: sce<scenario>_c<chapter>_<scene>
if "-" in a.scenes:
    lo, hi = a.scenes.split("/")[0].split("-")
    step = int((a.scenes + "/1").split("/")[1])
    todo = [n for k in range(step) for n in range(int(lo) + k, int(hi) + 1, step)]
else:
    todo = map(int, a.scenes.split(","))
g = AA6(f"{os.path.basename(a.out)}_{a.max}_{os.getpid()}", fps=a.max.split("+")[0])
t0 = time.time()
if a.gui:
    import json
    import numpy as np
    from rates import LO, addr, snap
    GUI = {v[1] + d: k for k, v in json.load(open("out/aa6/classes.json")).items() if k[0] in "ua" and (k.endswith("GUI") or k[0] == "a") for d in (0, -4)}
    KEYS = np.array(sorted(GUI), "<u4")


def screens():
    """GUI classes with an object in the heap now."""
    w = snap(g)
    w = w[(w >= KEYS[0]) & (w <= KEYS[-1])]
    return sorted({GUI[int(x)] for x in np.unique(w) if int(x) in GUI})


def scene(n, fps):
    name = T[n]
    sc, ch, no = int(name[3:5]), int(name[7:10]), int(name[11:15])
    d = f"{a.out}{fps}"
    f = f"{d}/{n:03d}_{name}.txt"
    os.makedirs(d, exist_ok=True)
    if os.path.exists(f):
        return
    fps, _, late = fps.partition("+")  # "30+3" = original, jump 3 VBlanks later: how much the original differs from itself
    g.load(a.state, float(fps))
    g.log_script()
    g.go(int(late or 0))
    g.jump(sc, ch, no)
    rows, last, u0, open_ = [], 0, g.updates(), []
    for v in range(a.vb):
        q = v - last
        g.step("A" if q >= 45 and (q - 45) % a.period < 5 else None)
        ev = g.events()
        if ev:
            last = v
            rows += [(v, g.updates() - u0, c, p) for c, p in ev]
        if a.gui and v % a.gui == a.gui - 1:
            open_.append((v, screens()))
        if a.every and v % a.every == a.every - 6:
            g.draw(True)
        if a.every and v % a.every == 1 and v > 1:
            g.draw(False)
            g.screenshot(f"{d}/pic/{n:03d}_{v // a.every:02d}.png")
        if q > 500:
            break
    with open(f, "w") as h:
        for r in rows:
            print(*r, file=h)
        old = set()
        for v1, l in open_:
            print("gui", v1, *[("+" if x in set(l) else "-") + x for x in sorted(old ^ set(l))], file=h)
            old = set(l)
        print("end", v + 1, "updates", g.updates() - u0, "events", len(rows), "actual %.2f" % g.main(0x34),
              "max %g" % g.main(0x30), file=h)
    print(n, name, fps, v + 1, g.updates() - u0, len(rows), round(time.time() - t0, 1), flush=True)
    if a.shot:
        g.dir = d
        g.shot(f"{n:03d}")


for n in todo:
    for fps in a.max.split(","):
        if time.time() - t0 < a.secs:
            try:
                scene(n, fps)
            except (RuntimeError, ValueError) as e:
                print(n, fps, "ERROR", e, flush=True)
