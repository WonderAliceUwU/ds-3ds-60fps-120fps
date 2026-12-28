"""Speed and difficulty, original against 120: the same random buttons, held by step of the game, and what every
character does with them: how long each state lasts, how often, how fast it moves, damage done and taken.

    python games/ssd120/notes/play_stats.py b1,a1 1,2,3 900        states, seeds, steps of the original (30 a second)

The two runs part ways soon (one hit a quarter of a step earlier changes the fight), so read the table as statistics:
many seeds, and the same means. States: out/ssd120/st/, saved with the codes off."""
import multiprocessing as mp
import os
import random
import sys
from collections import defaultdict

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, ROOT + "/tools")
from wm import M, events, exec_on, hooks_off, keys  # noqa: E402

COUNTER, CHARACTER, HERO_HURT, ENEMY_HURT = 0x02157FF0, 0x01FFA79C, 0x0206AA10, 0x020586EC
signed = lambda v: int(v) - (1 << 32) if int(v) >> 31 else int(v)


def play(seed, n):
    r, out = random.Random(seed), []
    while len(out) < n:
        c, left = r.random(), r.choice((2, 4, 10, 20))
        if c < .45:
            k = r.choice(["RIGHT", "LEFT", "RIGHT", "UP", "DOWN", "RIGHT+B", "LEFT+B", "RIGHT+R"])
        elif c < .9:
            k, left = r.choice(["Y", "Y", "Y", "X", "B", "A", "UP+Y", "DOWN+Y", "R", "L", "RIGHT+Y"]), 2
            out += [keys(k)] * 2 + [0] * 4
            continue
        else:
            k = ""
        out += [keys(k) if k else 0] * left
    return out[:n]


def name(m, obj):
    try:
        at = m.r(m.r(m.r(obj) - 4) + 4)
        s = b"".join(m.r((at & ~3) + 4 * j).to_bytes(4, "little") for j in range(12))[at & 3:].split(b"\0")[0].decode()
        return s.lstrip("0123456789").replace("FSMComp", "")
    except Exception:
        return "?"


def run(a):
    state, seed, steps, patch = a
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln",
          codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    hooks_off()
    m.f(0, n=40 if patch else 20)
    exec_on(CHARACTER, HERO_HURT, ENEMY_HURT)
    k, seen, first, last, now = play(seed, steps), {}, m.r(COUNTER), -1, {}
    stays, speed, hurt, t0 = defaultdict(list), defaultdict(list), defaultdict(list), m.t
    names = {}
    for guard in range(steps * 12):
        i = m.r(COUNTER) - first
        if i >= steps:
            break
        if i != last:
            last = i
            for im, at in list(seen.items()):
                if at < i - 1:
                    del seen[im]
                    now.pop(im, None)
                    continue
                fsm, actor = m.r(im + 0x13C), m.r(im)
                key = m.r(actor), m.r(m.r(fsm + 0xF4)), m.r(fsm + 0x14C)
                if key not in names:
                    names[key] = name(m, actor), name(m, m.r(fsm + 0xF4)) + "." + str(key[2] & 0xFFFF)
                age, x, y = m.r(fsm + 0x1A0), signed(m.r(im + 0x5C)), signed(m.r(im + 0x60))
                old = now.get(im)
                if old:
                    speed[names[old[0]]].append(abs(x - old[2]) + abs(y - old[3]))
                    if old[0] != key or age < old[1]:
                        stays[names[old[0]]].append(old[1] + 1)
                now[im] = key, age, x, y
        m.f(k[max(i, 0)])
        for e in events():
            pc = int(e["pc"]) & ~1
            if pc == CHARACTER:
                seen[int(e["r0"])] = m.r(COUNTER) - first
            elif pc == HERO_HURT:
                hurt["hero"].append(signed(e["r1"]) / 4096)
            else:
                hurt["enemy"].append(signed(e["r1"]) / 4096)
    return state, patch, dict(stays), dict(speed), dict(hurt), (m.t - t0), last


def main():
    states, seeds, steps = sys.argv[1].split(","), [int(s) for s in sys.argv[2].split(",")], int(sys.argv[3])
    jobs = [(s, q, steps, p) for s in states for q in seeds for p in (0, 1)]
    with mp.get_context("spawn").Pool(int(os.environ.get("JOBS", 2))) as pool:
        out = pool.map(run, jobs, chunksize=1)
    for st in states:
        tot = [[defaultdict(list), defaultdict(list), defaultdict(list), 0, 0] for _ in (0, 1)]
        for s, p, a, b, c, t, n in out:
            if s == st:
                for d, src in zip(tot[p], (a, b, c)):
                    for key, v in src.items():
                        d[key] += v
                tot[p][3] += t
                tot[p][4] += n
        o, q = tot
        print(f"\n{st}: steps a second {o[4] / o[3]:.2f} | {q[4] / q[3]:.2f}")
        for who in ("hero", "enemy"):
            def falls(v):
                d = [a - b for a, b in zip(v, v[1:]) if a > b]
                return f"{len(d)} hits, {sum(d):.0f}"
            print(f"  health lost, {who}: {falls(o[2][who])} | {falls(q[2][who])}")
        rows = sorted(set(o[0]) | set(q[0]), key=lambda x: (x[0], -len(o[0][x])))
        for key in rows:
            a, b, u, v = o[0][key], q[0][key], o[1][key], q[1][key]
            if len(a) + len(b) < 6:
                continue
            f = lambda z, w: f"{len(z):4d} x {sum(z) / max(1, len(z)):6.1f}  {sum(w) / max(1, len(w)) / 4096:5.2f}"
            print(f"  {key[0][:16]:16s} {key[1][:26]:26s} {f(a, u)} | {f(b, v)}")


if __name__ == "__main__":
    main()
