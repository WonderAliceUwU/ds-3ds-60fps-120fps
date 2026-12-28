"""Every map, 10 seconds of the same random buttons (held by step) in the original and with the codes: does it go on, at which rate?

    python games/ssd120/notes/sweep.py 1-91 [seed] [seconds]     needs the states L<map>_1 of `maps.py orig 1-91 1`

Table: steps of the original a second, updates of Spider-Man a second, new pictures a second, hits on Spider-Man and on enemies (damage),
longest time with nothing new in the upper screen (s), and who is there. A line that ends in <<< needs a look."""
import multiprocessing as mp
import os
import sys

from play_stats import CHARACTER, COUNTER, ENEMY_HURT, HERO_HURT, ROOT, name, play
from wm import M, events, exec_on, hooks_off

OUT = ROOT + "/out/ssd120/st/"


def run(a):
    where, patch, seed, secs = a
    try:
        m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=OUT + f"L{where:02d}_1.mln", codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    except SystemExit:
        return None
    m.f(0, n=80 if patch else 40)
    hooks_off()
    exec_on(CHARACTER, HERO_HURT, ENEMY_HURT)
    k, first, t0, names, ups, pics, old, hits, still, worst, stop = play(seed, secs * 30), m.r(COUNTER), m.t, {}, 0, 0, None, [0, 0], m.t, 0, 0
    while (i := m.r(COUNTER) - first) < secs * 30:
        c = m.r(COUNTER)
        m.f(k[max(0, min(i, len(k) - 1))])
        stop = 0 if m.r(COUNTER) != c else stop + 1
        if stop > 1200:
            break
        for e in events():
            pc, o = int(e["pc"]) & ~1, int(e["r0"])
            if pc == CHARACTER:
                if o not in names:
                    names[o] = name(m, m.r(o))
                ups += names[o] == "Spidey"
            else:
                hits[pc == ENEMY_HURT] += 1
        s = m.screens()[0].tobytes()
        if s != old:
            pics, still = pics + 1, m.t
        worst, old = max(worst, m.t - still), s
    t = m.t - t0
    m.shot(OUT + f"S{where:02d}{'co'[1 - patch]}.png")
    return (m.r(COUNTER) - first) / t, ups / t, pics / t, hits, worst, stop > 1200, " ".join(sorted(v for v in names.values() if v != "Spidey"))


if __name__ == "__main__":
    a, b = (sys.argv[1] + "-" + sys.argv[1]).split("-")[:2]
    seed, secs = int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 10
    ids = range(int(a), int(b) + 1)
    with mp.get_context("spawn").Pool(int(os.environ.get("JOBS", 6)), maxtasksperchild=8) as pool:
        out = pool.map(run, [(i, p, seed, secs) for i in ids for p in (0, 1)], chunksize=1)
    for i, o, c in zip(ids, out[::2], out[1::2]):
        if not o or not c:
            print(i, "no state")
            continue
        bad = c[5] or o[5] or c[0] < o[0] * .97 or (o[1] > 25 and c[1] < 3.8 * o[1]) or c[2] < 1.8 * o[2] and o[2] > 5 or c[4] > o[4] + .5
        f = lambda r: f"{r[0]:5.1f} {r[1]:5.1f} {r[2]:5.1f}  {r[3][0]:3d} {r[3][1]:3d}  {r[4]:4.2f}{' STOP' if r[5] else ''}"
        print(f"{i:3d} {f(o)} | {f(c)} {' '.join(dict.fromkeys(c[6].split() + o[6].split()))}{' <<<' if bad else ''}", flush=True)
