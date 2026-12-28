"""Every map, one short route (still, right, jump, left, jump, hit), original against codes: is Spider-Man in the same place at every step?

    JOBS=6 python games/ssd120/notes/paths.py 1-91        needs the states L<map>_1

The codes answer up to one step earlier, so each place is compared with the way around that step. Prints the maps where they are
more than 1.5 units apart for 8 steps: when, how much, and the damage taken until then (with enemies near, the fight itself parts)."""
import multiprocessing as mp
import os
import sys

from play_stats import CHARACTER, COUNTER, HERO_HURT, ROOT, name, signed
from wm import M, events, exec_on, hooks_off, keys

ROUTE = "_*20 RIGHT*45 RIGHT+B*4 RIGHT*16 _*30 LEFT*60 LEFT+B*4 LEFT*16 _*30 RIGHT*20 Y*2 _*25 LEFT*6 L*3 _*20"


def run(a):
    where, patch = a
    k = []
    for item in ROUTE.split():
        b, _, n = item.partition("*")
        k += [keys(b) if b != "_" else 0] * int(n)
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/L{where:02d}_1.mln", codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    m.f(0, n=80 if patch else 40)
    hooks_off()
    exec_on(CHARACTER, HERO_HURT)
    first, hero, at, hurt, t = m.r(COUNTER), None, {}, None, m.t
    while (i := m.r(COUNTER) - first) < len(k) and m.t - t < 20:
        m.f(k[max(i, 0)])
        for e in events():
            if int(e["pc"]) & ~1 == HERO_HURT:
                hurt = i if hurt is None else hurt
            elif hero is None and name(m, m.r(int(e["r0"]))) == "Spidey":
                hero = int(e["r0"])
        if hero:
            at[m.r(COUNTER) - first] = signed(m.r(hero + 0x5C)) / 4096, signed(m.r(hero + 0x60)) / 4096
    return where, patch, at, hurt


def near(x, y, way):
    """Distance from a point to the way between those points."""
    best = 1e9
    for (a, b), (c, d) in zip(way, way[1:] or way):
        n = (c - a) ** 2 + (d - b) ** 2
        t = max(0, min(1, ((x - a) * (c - a) + (y - b) * (d - b)) / n)) if n else 0
        best = min(best, ((x - a - t * (c - a)) ** 2 + (y - b - t * (d - b)) ** 2) ** .5)
    return best


if __name__ == "__main__":
    a, b = (sys.argv[1] + "-" + sys.argv[1]).split("-")[:2]
    with mp.get_context("spawn").Pool(int(os.environ.get("JOBS", 6))) as pool:
        out = pool.map(run, [(w, p) for w in range(int(a), int(b) + 1) for p in (0, 1)], chunksize=1)
    same = 0
    for (w, _, o, h), (_, _, c, g) in zip(out[::2], out[1::2]):
        gaps = [(near(x, y, [c[j] for j in range(i - 4, i + 3) if j in c]), i) for i, (x, y) in o.items() if i in c]
        bad = next((gaps[n] for n in range(len(gaps) - 8) if min(gaps[n:n + 8])[0] > 1.5), None)      # apart for 8 steps
        if not o or bad is None:
            same += bool(o)
            if not o:
                print(w, "no Spider-Man to follow")
        else:
            i = bad[1]
            print(f"{w}: apart from step {i} (hurt at {h} | {g}): {o[i][0]:.1f},{o[i][1]:.1f} | {c[i][0]:.1f},{c[i][1]:.1f}; most {max(gaps)[0]:.1f}; end {[round(v, 1) for v in list(o.values())[-1]]} | {[round(v, 1) for v in list(c.values())[-1]]}")
    print(same, "maps with the same path")
