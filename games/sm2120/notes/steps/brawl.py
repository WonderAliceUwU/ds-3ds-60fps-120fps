"""Fights that do not end: python brawl.py SECONDS FIRST_SEED LAST_SEED state...
Random play without START, the hero's health put back to 700 in every step. Counted, original at ARM9 x2 and codes at x4: hits taken, health
they took, and bodies that were moving and are gone (an enemy beaten, or left behind). The two runs part after some seconds, because a button is
seen sooner, so single runs differ by chance: only the sums over many seeds say something. The spread of the original is the last number."""
from lib import *
HEALTH, GM, MOVE = 0x0215B3EC, 0x0215B438, 0x0203B524
s = lambda v: v - (1 << 32) if v >> 31 else v


def run(st, new, seq):
    m = machine(st, new); hits = lost = beaten = play_ = 0; seen, last = {}, 0; now = [0]
    cb = CALLBACK(lambda pc, r: seen.__setitem__(r[1], now[0])); L.wm_cb(C.cast(cb, P)); exec_on(MOVE); m.w(HEALTH, 700); ok = 0
    for i, k in enumerate(seq):
        for _ in range(2 if new else 1): m.f(*k)
        now[0] = i
        if m.r(GM) == 14:
            play_ += 1; h = s(m.r(HEALTH))
            if 0 < 700 - h < 700 or h <= 0: hits += 1; lost += min(700 - h, 700)
            m.w(HEALTH, 700)
            for p in [p for p, t in seen.items() if i - t > 60]: beaten += 1; del seen[p]
        else: seen = {p: i for p in seen}
    hooks_off(); return hits, lost, beaten, play_ / 60


if __name__ == "__main__":
    secs, a, b = map(int, sys.argv[1:4])
    for st in sys.argv[4:]:
        r = []
        for seed in range(a, b + 1):
            seq = [((0 if q[0] & wm.KEY["START"] else q[0]),) + tuple(q[1:]) for q in chance(seed, secs * 60)]
            r.append([run(st, n, seq) for n in (False, True)])
        t = np.array(r, float)
        for n in (0, 1): print(st, "codes   " if n else "original", "hits %d, health %d, gone %d, seconds in play %d" % tuple(t[:, n].sum(0)), "| hits by seed", t[:, n, 0].astype(int).tolist(), flush=True)
