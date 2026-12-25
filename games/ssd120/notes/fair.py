"""The same fight many times, original against codes: same start, same buttons by step, same random numbers per decision.

    python games/ssd120/notes/fair.py L05_1,L75_1 1-8 900 [runs at once]      states, seeds, steps of the original

Spider-Man's health is filled up every step and the enemies' after every hit, so nobody dies and the fight stays the same one.
Prints damage and hits a fight, taken and done, with the standard error, how much longer the way run is, and the bullets."""
import collections
import multiprocessing as mp
import os
import random
import subprocess
import sys
import tempfile

from play_stats import CHARACTER, COUNTER, ENEMY_HURT, HERO_HURT, ROOT, name, signed
from wm import M, events, exec_on, hooks_off, keys

CAVE, RAND, HUD = 0x02001C00, 0x0202450C, 0x02162D20
HERE = os.path.dirname(os.path.abspath(__file__))
FIGHT = [(0, "Y", 2), (8, "Y", 2), (16, "Y", 2), (24, "Y", 2), (34, "LEFT", 14), (50, "Y", 2), (58, "UP+Y", 2), (72, "Y", 2), (84, "RIGHT", 14),
         (100, "Y", 2), (108, "Y", 2), (116, "B", 6), (126, "Y", 2), (140, "X", 2), (156, "RIGHT+Y", 2), (170, "LEFT+Y", 2)]


def code():
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(["arm-none-eabi-as", "-march=armv5te", HERE + "/fair.s", "-o", t + "/a.o"], check=True)
        subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", t + "/a.o", t + "/a.bin"], check=True)
        b = open(t + "/a.bin", "rb").read()
    return [int.from_bytes(b[i:i + 4], "little") for i in range(0, len(b), 4)]


def press(seed, i):
    r = random.Random(seed * 7919)
    walk, d = r.randint(0, 20), r.choice(("LEFT", "RIGHT"))
    wait = walk + r.randint(0, 15)
    if i < wait:
        return keys(d) if i < walk else 0
    i, k = (i - wait) % 190, 0
    for a, b, c in FIGHT:
        if a <= i < a + c:
            k |= keys(b)
    return k


def run(a):
    state, seed, steps, patch, cave = a
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln",
          codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    m.f(0, n=80 if patch else 40)
    for i, x in enumerate(cave):
        m.w(CAVE + 4 * i, x)
    for i in range(64):
        m.w(0x02001D00 + 4 * i, 0)
    m.w(0x02001E00, seed * 0x2545F491 + 12345 & 0xFFFFFFFF)
    m.w(RAND, 0x46C04778)  # bx pc; nop
    m.w(RAND + 4, 0xEA000000 | (CAVE - RAND - 12) >> 2 & 0xFFFFFF)
    hooks_off()
    exec_on(CHARACTER, HERO_HURT, ENEMY_HURT, CAVE)
    first, full, n, life, last, way, dice, old, states = m.r(COUNTER), m.r(m.r(HUD) + 0x1C), [0] * 4, {}, -1, 0, collections.Counter(), None, {}
    hero = None
    log = []
    for _ in range(steps * 12):
        i = m.r(COUNTER) - first
        if i >= steps:
            break
        if i != last:
            last = i
            if hero:
                x = signed(m.r(hero + 0x5C)) / 4096
                way += abs(x - old) if old is not None and abs(x - old) < 8 else 0
                old = x
                f = m.r(hero + 0x13C)
                key = name(m, m.r(f + 0xF4)) + f".{m.r(f + 0x14C) & 0xFFFF}"
                states[key] = states.get(key, 0) + 1
        m.f(press(seed, i))
        h, struck = m.r(HUD), set()
        for e in events():
            pc, r0, r1 = int(e["pc"]) & ~1, int(e["r0"]), signed(e["r1"])
            if pc == CHARACTER:
                if hero is None and name(m, m.r(r0)) == "Spidey":
                    hero = r0
            elif pc == CAVE:
                dice[int(e["lr"])] += 1
            elif pc == HERO_HURT:
                d = full - r1 / 4096
                if d > 0:
                    n[0] += d
                    n[1] += 1
                    log.append((i, "taken", d))
            else:
                struck.add(r0)
                life.setdefault(r0, []).append((i, r1, None))
        if h:
            m.w(h + 0x18, full)
        for o in struck:  # only now: later the object may be gone, and its memory somebody else's
            v = life[o]
            top = v[0][3] if len(v[0]) > 3 else None
            now = signed(m.r(o + 0x14))
            if top is None:
                life[o][0] = (*v[0], now)
                continue
            if now < top:
                n[2] += (top - now) / 4096
                n[3] += 1
                log.append((i, "done", (top - now) / 4096))
                m.w(o + 0x14, top & 0xFFFFFFFF)
    n.append(way)
    n.append(sum(len(v) for v in life.values()))
    return n, dict(dice), states, last, log


if __name__ == "__main__":
    a, b = map(int, sys.argv[2].split("-"))
    seeds, steps, cave = range(a, b + 1), int(sys.argv[3]), code()
    names = sys.argv[1].split(",")
    jobs = [(s, q, steps, p, cave) for s in names for p in (0, 1) for q in seeds]
    with mp.get_context("spawn").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
        out = pool.map(run, jobs, chunksize=1)
    for i, s in enumerate(names):
        got = [out[(2 * i + p) * len(seeds):(2 * i + p + 1) * len(seeds)] for p in (0, 1)]
        for j, what in enumerate(("damage taken", "hits taken", "damage done", "hits done", "way run", "health of an enemy set")):
            row = []
            for g in got:
                x = [r[0][j] for r in g]
                mean = sum(x) / len(x)
                row.append(f"{mean:7.1f} +-{(sum((y - mean) ** 2 for y in x) / max(1, len(x) - 1) / len(x)) ** .5:5.1f}")
            print(f"{s} {what:13s}", " | ".join(row), "   each:", *(f"{r[0][j]:.0f}" for r in got[0]), "|", *(f"{r[0][j]:.0f}" for r in got[1]))
        t = [collections.Counter() for _ in (0, 1)]
        d = [collections.Counter() for _ in (0, 1)]
        for p in (0, 1):
            for r in got[p]:
                t[p].update(r[2])
                d[p].update(r[1])
        print("  steps in each state:", ", ".join(f"{k} {t[0][k]}|{t[1][k]}" for k in sorted(set(t[0]) | set(t[1]), key=lambda k: -t[0][k])[:12]))
        print("  random numbers per place:", ", ".join(f"{k:X} {d[0][k]}|{d[1][k]}" for k in sorted(set(d[0]) | set(d[1]))), "\n", flush=True)
