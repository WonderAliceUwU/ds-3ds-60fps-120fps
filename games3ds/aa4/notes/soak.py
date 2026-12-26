"""Long runs with the mod.
    soak.py boot orig|patch|patch60 SEED   from power on, with the mod installed as a player does (not written over a state), then New Game and random keys
    soak.py play STATE STEPS SEED          the patch over a state, random keys and touches
    soak.py sixty STATE STEPS              the patch with the display at 60 Hz against the original: same game memory, one picture per step"""
import os
import random
import sys

sys.path.insert(0, "games3ds/aa4/notes")
from aa4 import AA4, IPS

STEP, PIC = 0x3DE8F4, 0x360164
KEYS = ["A"] * 6 + ["B", "UP", "DOWN", "LEFT", "RIGHT", "X", "L", "R", None, None]


def play(g, n, seed, name, every=1800):
    """steps and pictures a second in each stretch of 30 s; a stretch with the same picture on screen all along counts as stopped"""
    r = random.Random(seed)
    cnt = [0, 0]
    last = [g.read(STEP), g.read(PIC)]

    def each():
        now = [g.read(STEP), g.read(PIC)]
        for i in (0, 1):
            cnt[i] += now[i] != last[i]
        last[:] = now
    g.each = each
    out, keys, left, seen = [], None, 0, set()
    for i in range(n):
        if left == 0:
            left = r.choice((4, 8, 20, 40))
            k = r.choice(KEYS)
            keys = [k] if k and left <= 20 else None
            g.touch = (r.randrange(10, 310), r.randrange(10, 230)) if r.random() < .25 and left < 20 else None
        left -= 1
        g.step(keys)
        if i % 60 == 0:
            seen.add(g.read_bytes(0x3DE8F8, 16).hex() + str(g.read(0x3DF550)))
        if i % every == every - 1:
            out.append((round(cnt[0] * 60 / every, 1), round(cnt[1] * 60 / every, 1), len(seen)))
            cnt[:] = [0, 0]
            seen.clear()
    g.each, g.touch = None, None
    print("SOAK", name, "steps/s min", min(o[0] for o in out), "max", max(o[0] for o in out), "| pictures/s min", min(o[1] for o in out), "max",
          max(o[1] for o in out), "| different places per stretch min", min(o[2] for o in out), "|", out if len(out) < 13 else out[::len(out) // 12])
    g.shot("end")


def main():
    a = sys.argv
    if a[1] == "boot":
        g = AA4(f"boot{a[2]}{a[3]}", ips=None if a[2] == "orig" else IPS, fps=120 if a[2] == "patch" else 60)
        g.draw(False)
        first = None
        for i in range(1500):
            g.step()
            if first is None and g.read(STEP):
                first = i
        g.shot("title")
        print("SOAK boot", a[2], "installed", hex(g.read(0x1031A8)), "first step at", first, "routine", g.read_bytes(0x3DE8FC, 4).hex())
        play(g, 5400, int(a[3]), f"boot {a[2]}")
    if a[1] == "play":
        g = AA4(f"soak{a[2]}{a[4]}", fps=120)
        g.load(f"out/aa4/{a[2]}.st", patch=True)
        g.go(60)
        play(g, int(a[3]), int(a[4]), a[2])
    if a[1] == "sixty":
        logs = []
        for p in (False, True):
            g = AA4(f"sixty{a[2]}{p}")
            g.load(f"out/aa4/{a[2]}.st", patch=p)
            log = []
            for i in range(int(a[3])):
                g.step(["A"] if i % 50 < 5 else None)
                log.append((g.read(STEP), g.read(PIC) - 0, g.read_bytes(0x3DE8F4, 0x1000)))
            logs.append(log)
        o, p = logs
        same = sum(x[2] == y[2] for x, y in zip(o, p))
        pics = [sum(l[i][1] != l[i - 1][1] for i in range(1, len(l))) for l in logs]
        print("SOAK 60 Hz", a[2], "same memory in", same, "of", len(o), "refreshes | pictures", *pics)
    sys.stdout.flush()
    os._exit(0)


main()
