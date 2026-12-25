"""How many steps a second does the game really take in play, and at the original's speed?

    python games/ssd120/notes/passes.py a1,L14 "RIGHT*30 _*15 RIGHT+B*20 _*40"       buttons by step of the original (30 a second)

Per state, original | codes: steps counted by the game a second (0x02157FF0: once per ORIGINAL step in both, the "steps/s" of maps.py),
passes of the main loop, updates of Spider-Man, different positions of Spider-Man, new pictures, and where he is after each second."""
import multiprocessing as mp
import sys

from play_stats import CHARACTER, COUNTER, ROOT, name, signed
from wm import M, events, exec_on, hooks_off, keys

LOOP = 0x02008EC0


def script(s):
    out = []
    for item in s.split():
        k, _, n = item.partition("*")
        out += [0 if k == "_" else keys(k)] * int(n or 1)
    return out


def run(a):
    state, text, patch = a
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln",
          codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    m.f(0, n=80 if patch else 40)
    hooks_off()
    exec_on(CHARACTER, LOOP)
    k, first, t0, hero, old, pic = script(text), m.r(COUNTER), m.t, None, None, None
    n = dict(loop=0, hero=0, moves=0, pics=0)
    way, moving = [], 0
    while (i := m.r(COUNTER) - first) < len(k):
        m.f(k[i])
        for e in events():
            if int(e["pc"]) & ~1 == LOOP:
                n["loop"] += 1
                continue
            im = int(e["r0"])
            hero = hero or (im if name(m, m.r(im)) == "Spidey" else None)
            n["hero"] += im == hero
        if hero:
            p = signed(m.r(hero + 0x5C)), signed(m.r(hero + 0x60))
            n["moves"] += p != old
            old = p
            if len(way) < (i + 1) // 30:
                way.append(tuple(round(v / 4096, 1) for v in p))
        s = m.screens()[0].tobytes()
        n["pics"] += s != pic
        pic = s
    t = m.t - t0
    return state, patch, (m.r(COUNTER) - first) / t, {q: v / t for q, v in n.items()}, way


if __name__ == "__main__":
    jobs = [(s, sys.argv[2], p) for s in sys.argv[1].split(",") for p in (0, 1)]
    with mp.get_context("spawn").Pool(4) as pool:
        for s, p, c, n, way in pool.imap(run, jobs):
            print(f"{s:7s}{'codes   ' if p else 'original'} counter {c:5.1f}/s  main loop {n['loop']:5.1f}/s  Spider-Man updated {n['hero']:5.1f}/s, "
                  f"moves {n['moves']:5.1f}/s  pictures {n['pics']:5.1f}/s  at each second {way}")
