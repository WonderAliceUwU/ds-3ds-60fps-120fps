"""Long runs with the mod.
    soak.py boot orig|patch|patch60 SEED   from power on, with the mod installed as a player does (not written over a state), then New Game and random keys
    soak.py play STATE STEPS SEED          the patch over a state, random keys and touches
    soak.py sixty STATE STEPS              the patch with the display at 60 Hz against the original: same game memory, one picture per step"""
import os
import random
import sys

sys.path.insert(0, "games3ds/aat/notes")
from aat import AAT, IPS

STEP, PIC = 0x3B1A28, 0x2DF1FC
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
            seen.add(g.read_bytes(STEP + 8, 16).hex() + str(g.read(0x3B1F98)))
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
        g = AAT(f"boot{a[2]}{a[3]}", ips=None if a[2] == "orig" else IPS, fps=120 if a[2] == "patch" else 60)
        g.draw(False)
        first = None
        for i in range(1500):
            g.step()
            if first is None and g.read(STEP):
                first = i
        g.shot("title")
        print("SOAK boot", a[2], "installed", hex(g.read(0x101778)), "first step at", first, "routine", g.read_bytes(STEP + 8, 4).hex())
        play(g, 5400, int(a[3]), f"boot {a[2]}")
    if a[1] == "play":
        g = AAT(f"soak{a[2]}{a[4]}", fps=120)
        g.load(f"out/aat/{a[2]}.st", patch=True)
        g.go(60)
        play(g, int(a[3]), int(a[4]), a[2])
    if a[1] == "sixty":
        import pickle
        import subprocess
        f = f"out/aat/sixty_{a[2]}_"
        if len(a) > 4:
            g = AAT(f"sixty{a[2]}{a[4]}")
            g.load(f"out/aat/{a[2]}.st", patch=a[4] == "patch")
            g.bot(50)
            log = []
            for i in range(int(a[3])):
                g.step()
                log.append((g.read(STEP), g.read(PIC), g.read_bytes(STEP, 0x1600)))
            pickle.dump(log, open(f + a[4], "wb"))
            os._exit(0)
        [p.wait() for p in [subprocess.Popen([sys.executable] + a + [m], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for m in ("orig", "patch")]]
        logs = o, p = [pickle.load(open(f + m, "rb")) for m in ("orig", "patch")]
        import survey
        O, P = ({x[0]: survey.state(x[2]) for x in l} for l in logs)  # by step: the patch needs some to notice the display
        both = sorted(set(O) & set(P))
        same = sum(O[k] == P[k] for k in both)
        pics = [sum(l[i][1] != l[i - 1][1] for i in range(1, len(l))) for l in logs]
        print("SOAK 60 Hz", a[2], "same memory in", same, "of", len(both), "steps, the patch behind by", o[-1][0] - p[-1][0], "| pictures", *pics)
    sys.stdout.flush()
    os._exit(0)


main()
