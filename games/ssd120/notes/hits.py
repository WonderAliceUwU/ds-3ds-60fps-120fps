"""Hits taken and done with random buttons: original | original with other random numbers | codes. How much of a gap is luck?

    python games/ssd120/notes/hits.py L05,L18 1-8 400        states, seeds, steps [, runs at once]

Prints, per state, the mean of hits a run and its standard error."""
import multiprocessing as mp
import sys

from play_stats import COUNTER, ENEMY_HURT, HERO_HURT, ROOT, play
from wm import M, events, exec_on, hooks_off


def run(a):
    state, seed, steps, v = a
    m = M("ssd120", refresh=2 if v == 2 else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln",
          codes=ROOT + "/games/ssd120/codes.txt" if v == 2 else None)
    if v == 1:
        m.w(0x0215E084, m.r(0x0215E084) - 7)
        m.w(0x0215E088, m.r(0x0215E088) + 28)
    m.f(0, n=40 if v == 2 else 20)
    hooks_off()
    exec_on(HERO_HURT, ENEMY_HURT)
    k, first, n = play(seed, steps), m.r(COUNTER), [0, 0]
    while (i := m.r(COUNTER) - first) < steps:
        m.f(k[i])
        for e in events():
            n[int(e["pc"]) & ~1 == ENEMY_HURT] += 1
    return n


if __name__ == "__main__":
    a, b = map(int, sys.argv[2].split("-"))
    seeds, steps = range(a, b + 1), int(sys.argv[3])
    jobs = [(s, q, steps, v) for s in sys.argv[1].split(",") for v in (0, 1, 2) for q in seeds]
    with mp.get_context("spawn").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 2) as pool:
        out = pool.map(run, jobs, chunksize=1)
    for i, s in enumerate(sys.argv[1].split(",")):
        for who in (0, 1):
            row = []
            for v in range(3):
                x = [o[who] for o in out[(3 * i + v) * len(seeds):(3 * i + v + 1) * len(seeds)]]
                mean = sum(x) / len(x)
                row.append(f"{mean:5.1f} +-{(sum((y - mean) ** 2 for y in x) / (len(x) - 1) / len(x)) ** .5:4.1f}")
            print(s, "hits on " + ("Spider-Man" if not who else "enemies   "), " | ".join(row), flush=True)
