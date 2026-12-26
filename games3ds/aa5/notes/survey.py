"""Open scenes through the game's jump and log the time of every script command, at 60 or at 120 updates a second.

    python games3ds/aa5/notes/survey.py OUTDIR 60|120 STATE FIRST-LAST[/STEP]|N,N,... [--vb 1500] [--shot]

A rate "60+3" jumps 3 VBlanks later (original against itself). STATE is a title-screen state made with the cheats off. One rate per run (60 = original, 120 = the release patch); several runs
can share the folder, each scene is done once. The
player is a bot: A when nothing has happened for 45 VBlanks. One text file per scene in OUTDIR60 and OUTDIR120: VBlank, updates, command,
parameter; the last line is a summary. compare.py reads two such folders.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, "games3ds/aa5/notes")
import kinds
import scenes
from aa5 import AA5

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("max"); ap.add_argument("state"); ap.add_argument("scenes")
ap.add_argument("--vb", type=int, default=1500)
ap.add_argument("--period", type=int, default=40, help="VBlanks between presses of the bot")
ap.add_argument("--shot", action="store_true")
ap.add_argument("--gui", action="store_true", help="note in OUTDIR<fps>/gui/ which screens (GUI classes) are open at the end")
ap.add_argument("--secs", type=float, default=1e9)
a = ap.parse_args()
T = scenes.table()
have = kinds.commands()
if "-" in a.scenes:
    lo, hi = a.scenes.split("/")[0].split("-")
    step = int((a.scenes + "/1").split("/")[1])
    todo = [n for k in range(step) for n in range(int(lo) + k, int(hi) + 1, step)]
else:
    todo = map(int, a.scenes.split(","))
g = AA5(f"{os.path.basename(a.out)}_{a.max}_{os.getpid()}", fps=a.max.split("+")[0])
t0 = time.time()


if a.gui:
    import json
    import numpy as np
    from rates import snap
    GUI = {v[1] - o: k for o in (0, 4) for k, v in json.load(open("out/aa5/classes.json")).items() if k[0] == "a" or k.endswith("GUI")}


def scene(n, fps):
    _, sc, ch, no, name, _ = T[n]
    d = f"{a.out}{fps}"
    f = f"{d}/{n:03d}_{name}.txt"
    os.makedirs(d, exist_ok=True)
    if name not in have or os.path.exists(f):
        return
    fps, _, late = fps.partition("+")  # "60+3" = original, jump 3 VBlanks later: how much the original differs from itself
    g.load(a.state, float(fps))
    g.log_script()
    g.go(int(late or 0))
    g.jump(sc, ch, no)
    rows, last, u0 = [], 0, g.updates()
    for v in range(a.vb):
        q = v - last
        g.step("A" if q >= 45 and (q - 45) % a.period < min(5, a.period // 2) else None)
        ev = g.events()
        if ev:
            last = v
            rows += [(v, g.updates() - u0, c, p) for c, p in ev]
        if q > 400:
            break
    with open(f, "w") as h:
        for r in rows:
            print(*r, file=h)
        print("end", v + 1, "updates", g.updates() - u0, "events", len(rows), "actual %.2f" % g.main(0x34),
              "max %g" % g.main(0x30), file=h)
    print(n, name, fps, v + 1, g.updates() - u0, len(rows), round(time.time() - t0, 1), flush=True)
    if a.gui:
        w = np.unique(snap(g))
        os.makedirs(f"{d}/gui", exist_ok=True)
        with open(f"{d}/gui/{n:03d}.txt", "w") as h:
            print(*sorted({GUI[int(x)] for x in w[np.isin(w, list(GUI))]}), file=h)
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
