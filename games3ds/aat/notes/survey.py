"""Scenes from their start, original and patch, game memory compared step by step.

    survey.py all first|deep [JOBS]    first = the first message of the 80 scenarios; deep = messages spread over every scenario
    survey.py report first|deep
    survey.py run MODE SET N,N...  (what `all` starts)

A bot presses A every 15 steps (by the game's own step counter, so that both runs press in the same steps)."""
import glob
import hashlib
import os
import pickle
import shutil
import sys
import time

import numpy as np

sys.path.insert(0, "games3ds/aat/notes")
COUNT, PRES, REFRESH, SEED = 0x3B1A28, 0x2DF1FC, 0x549AE0 + 0x154, 0x3B1A28 + 0x3C
SCENARIOS = {1: 35, 2: 22, 3: 23}
HOME = {(1, 23): 22, (1, 29): 28, (1, 30): 28}  # these three change to another scenario by themselves
STEPS = {"first": 1500, "deep": 500, "ep5": 400, "near": 500}
SIZE = 0x1600


def state(d):
    """Hash of the game's work memory without its step number and without pointers to the heap (the patch takes some of it)."""
    w = np.frombuffer(d[4:], "<u4").copy()
    w[(w >= 0x14000000) & (w < 0x1C000000)] = 0
    return hashlib.md5(w.tobytes()).digest()[:8]


def places(which):
    p = [(g, s) for g, n in SCENARIOS.items() for s in range(n)]
    if which == "first":
        return [(g, s, 0x80) for g, s in p]
    if which == "ep5":  # the fifth episode of the first game has the minigames
        return [(1, s, round(0.03 + k / 16, 3)) for s in range(17, 35) for k in range(16)]
    if which == "near":  # beside the 28 of "deep" that crash the original too when entered from nowhere
        bad = {(1, 17): (.6, .8), (1, 19): (.6,), (1, 20): (.8,), (1, 21): (.4, .6, .8), (1, 22): (.8,), (1, 25): (.6, .8), (1, 26): (.6, .8), (1, 27): (.2, .4, .6, .8),
               (1, 32): (.6, .8), (1, 33): (.8,), (1, 34): (.2, .4, .6, .8), (3, 5): (.8,), (3, 13): (.8,), (3, 14): (.8,), (3, 21): (.6, .8)}
        return [(*k, round(f + d, 2)) for k, F in bad.items() for f in F for d in (-.07, .06)]
    return [(g, s, f) for g, s in p for f in (0.2, 0.4, 0.6, 0.8)]  # part of the way through its messages


def alive(g):
    """One refresh; False if the game has crashed: some messages cannot be entered from nowhere, and then every refresh takes seconds"""
    t = time.time()
    g.step()
    return time.time() - t < 1.5


def enter(g, gm, sc, m, mult):
    """After load() of the episode selection: jump, and go on refresh by refresh until the first step of the scene. False = it does not start.
    From there on all runs have the same step number and random seed."""
    old, g.mult = g.mult, mult
    g.jump(sc, 0x80 if m < 1 else m)
    if m < 1:  # the script says how many messages it has only once it is loaded: choose before the first one is asked for
        for _ in range(400):
            g.go(1)
            n = g.read(0x3F9250, "u16")
            if g.read(COUNT + 0x89, "u8") == sc and g.read(COUNT + 8, "u8") in (4, 5) and 1 < n < 400:
                g.write(g.CELLS + 4, 0x80 + int(n * m))
                break
    g.mult = 1
    for _ in range(700 * mult):
        if g.read(COUNT + 0x89, "u8") == HOME.get((gm, sc), sc) and g.read(COUNT + 8, "u8") in (4, 5) and g.read(COUNT + 9, "u8") == 1 and 0x80 <= g.message() < 0xFFFF:
            g.write(COUNT, 0x10000)
            g.write(SEED, 0x1234, 2)
            return True
        if not alive(g):
            break
    return False


def run(mode, which, todo, tag="", steps=None, keep=False, pre=0):
    import pool
    from aat import AAT
    g = AAT(f"sv{mode}{which}{os.getpid() if not tag else tag}", fps=120 if mode == "patch" else 60)
    steps = steps or STEPS[which]
    for i, (gm, sc, m) in enumerate(todo) if keep else ((i, places(which)[i]) for i in todo):
        pool.at(i)
        g.load(f"out/aat/episel{gm}.st", patch=mode == "patch")
        g.bot()
        g.go(pre)
        name = f"{gm}_{sc:02d}_{int(m * 100 if m < 1 else m):02x}"
        mult = g.mult
        log, vb, last, late = [], 0, 0x10000, None
        ok = enter(g, gm, sc, m, mult)
        start = g.message()
        while ok and len(log) < steps and vb < (steps + 600) * mult:  # one refresh at a time: every step of the game is seen
            if not alive(g):
                log.append("crash")
                break
            vb += 1
            if late is not None and g.read(COUNT) == last:  # now that step is over, also a long one: read it again
                d = g.read_bytes(COUNT, SIZE)
                log[-1] = log[-1][:5] + (state(d), log[-1][6]) + ((d,) if keep else ())
            late = None
            if g.read(COUNT) != last:
                last = late = g.read(COUNT)
                d = g.read_bytes(COUNT, SIZE)
                log.append((last, g.read(PRES), d[8:12], g.message(), start, state(d), g.read(REFRESH)) + ((d,) if keep else ()))
        g.mult = mult
        pickle.dump(log, open(f"out/aat/survey/{which}{tag}/{name}_{mode}.pkl", "wb"))


def report(which):
    rows = []
    for f in sorted(glob.glob(f"out/aat/survey/{which}/*_orig.pkl")):
        q = f.replace("_orig", "_patch")
        if not os.path.exists(q):
            continue
        o, p = (pickle.load(open(x, "rb")) for x in (f, q))
        name = os.path.basename(f)[:7]
        if "crash" in o or "crash" in p:
            rows.append((name, "the game crashes", "crash" in o, "crash" in p))
            continue
        if min(len(o), len(p)) < 30:
            rows.append((name, "did not start", len(o), len(p)))
            continue
        P, O = {e[0]: e for e in p}, {e[0]: e for e in o}
        both = sorted(set(O) & set(P))
        same = sum(O[c][5] == P[c][5] for c in both)
        far = run_ = 0  # one or two steps by themselves: read in the middle of a long step. A longer run is a real difference
        first = None
        for c in both:
            run_ = 0 if O[c][5] == P[c][5] else run_ + 1
            if run_ > 3 and first is None:
                first = c - run_ + 1 - both[0]
        dur = lambda D, r: (D[both[-1]][6] - D[both[0]][6]) * 60 / r
        sps = lambda L, j, r: (L[-1][j] - L[0][j]) * r / (L[-1][6] - L[0][6])
        # pictures: counted by the changes of the refresh in which the last one was shown cannot be seen here; the refreshes with a new one are in rate.py
        rows.append((name, same / len(both), first, dur(P, 120) - dur(O, 60), sps(o, 0, 60), sps(p, 0, 120), len(both), o[-1][2].hex(), hex(o[0][4]), hex(p[0][4]), len({e[3] for e in o})))
    ok = [r for r in rows if len(r) > 4]
    eq = [r for r in ok if r[2] is None]
    print(f"places {len(rows)}, started {len(ok)}, game memory equal in every step {len(eq)}, steps compared {sum(r[6] for r in ok)}")
    print(f"steps/s original {min(r[4] for r in ok):.1f}-{max(r[4] for r in ok):.1f} patch {min(r[5] for r in ok):.1f}-{max(r[5] for r in ok):.1f}")
    d = [r[3] for r in ok]
    print(f"time of the patch against the original in the same steps: {min(d):.1f} to {max(d):.1f} refreshes of 1/60 s")
    for r in rows:
        if len(r) <= 4:
            print(r)
        elif r[2] is not None or r[8] != r[9]:
            print(f"{r[0]} equal {r[1]:.3f} first different step {r[2]} of {r[6]}, {r[3]:.0f} refreshes more, steps {r[4]:.1f}/{r[5]:.1f} mode {r[7]} start {r[8]}/{r[9]}")


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "run":
        run(a[2], a[3], [int(x) for x in a[4].split(",")])
        shutil.rmtree(f"out/aat/save_sv{a[2]}{a[3]}{os.getpid()}", ignore_errors=True)
        os._exit(0)
    if a[1] == "all":
        import pool
        os.makedirs(f"out/aat/survey/{a[2]}", exist_ok=True)
        for f in glob.glob(f"out/aat/survey/{a[2]}/*.pkl"):
            os.remove(f)
        P = places(a[2])
        n = int(a[3]) if len(a) > 3 else 4
        h = [pool.run(lambda L, m=m: [sys.executable, __file__, "run", m, a[2], ",".join(map(str, L))], len(P), n) for m in ("orig", "patch")]
        print("hung in the original", [P[i] for i in h[0]], "in the patch", [P[i] for i in h[1] if i not in h[0]])
    report(a[2])
