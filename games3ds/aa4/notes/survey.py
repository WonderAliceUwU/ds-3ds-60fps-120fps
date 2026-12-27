"""Every message of every scenario from its start, original and patch.   survey.py run SCENARIO MODE | survey.py all [JOBS] | survey.py report

A bot presses A every 15 steps (by the game's own step counter, so that both runs press in the same steps)."""
import glob
import hashlib
import os
import pickle
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, "games3ds/aa4/notes")
STEPS = 1500
COUNT, PRES, SCR = 0x3DE8F4, 0x360164, 0x3DF544
OUT = "out/aa4/survey"


def state(d):
    """Hash of the game's work memory without its step number and without pointers to the heap (the patch takes some of it)."""
    w = np.frombuffer(d[4:], "<u4").copy()
    w[(w >= 0x30000000) & (w < 0x33900000)] = 0
    return hashlib.md5(w.tobytes()).digest()[:8]


def run(n, mode, first=0x80, count=99, pre=0, tag=""):
    """pre: refreshes let go by before the jump, so that loads fall in another moment"""
    from aa4 import AA4
    g = AA4(f"sv{n}{mode}{tag}", fps=120 if mode == "patch" else 60)
    m, total, end = first, first - 0x7F, first + count
    while m < min(0x80 + total, end):
        if (n, m) == (17, 0x8F):  # entered from nowhere it hangs the game, the original too
            m += 1
            continue
        g.load("out/aa4/episel.st", patch=mode == "patch")
        g.go(3 if mode == "control" else pre)
        g.jump(n, m)
        log, c0, last, total_vb, held = [], None, None, 0, None
        mult, g.mult = g.mult, 1  # one refresh at a time: every step of the game is seen, at the same point in both runs
        while len(log) < STEPS and total_vb < (STEPS + 600) * mult:
            c = g.read(COUNT)
            if c0 is None:
                if g.read(SCR + 0x4A, "u16") == m and g.read(0x3DEA45, "u8") == n and g.read(0x3DE8FD, "u8") == 1:
                    # loads end some steps sooner or later: same step number and same random seed for all runs from here
                    g.write(COUNT, 0x10000)
                    g.write(0x3DEA08, 0x1234, 2)
                    c0 = c = last = 0x10000
                    total = g.messages()
                    g.started()
                elif total_vb > 700 * mult:
                    break
            key = "A" if c0 and (c - c0) % 15 < 3 else None
            # with the patch there is one refresh more between two steps, and a press would arrive one step sooner: hold it back that long
            g.step(key if mult == 1 else held)
            held = key
            total_vb += 1
            if c0 and g.read(COUNT) != last:
                last = g.read(COUNT)
                d = g.read_bytes(COUNT, 0x1600)
                log.append((last, g.read(PRES), d[8:12], g.read(SCR + 0x4A, "u16"), g.read(SCR + 0xC), state(d), g.read(0x52A0C8 + 0x154)) + ((d,) if tag else ()))
        g.mult = mult
        pickle.dump(log, open(f"{OUT}/{n:02d}_{m:02x}_{mode}{tag}.pkl", "wb"))
        m += 1


def report():
    rows = []
    for f in sorted(glob.glob(f"{OUT}/*_orig.pkl")):
        q = f.replace("orig", "patch")
        if not os.path.exists(q):
            continue
        o, p = (pickle.load(open(x, "rb")) for x in (f, q))
        name = os.path.basename(f)[:5]
        if min(len(o), len(p)) < 30:
            rows.append((name, "did not start", len(o), len(p)))
            continue
        P, O = {e[0]: e for e in p}, {e[0]: e for e in o}
        both = sorted(set(O) & set(P))
        same = sum(O[c][5] == P[c][5] for c in both)
        # one or two steps by themselves: read in the middle of a long step. A longer run is a real difference
        far = run_ = 0
        first = None
        for c in both:
            run_ = 0 if O[c][5] == P[c][5] else run_ + 1
            if run_ > 3 and first is None:
                first = c - run_ + 1 - both[0]
            far = max(far, run_)
        dur = lambda D, r: (D[both[-1]][6] - D[both[0]][6]) * 60 / r
        sps = lambda L, j, r: (L[-1][j] - L[0][j]) * r / (L[-1][6] - L[0][6])
        rows.append((name, same / len(both), first, dur(P, 120) - dur(O, 60), sps(o, 0, 60), sps(p, 0, 120), sps(o, 1, 60), sps(p, 1, 120), o[-1][2].hex()))
    ok = [r for r in rows if len(r) > 4]
    eq = [r for r in ok if r[2] is None]
    print(f"places {len(rows)}, started {len(ok)}, game memory equal in every step {len(eq)}")
    print(f"steps/s original {min(r[4] for r in ok):.1f}-{max(r[4] for r in ok):.1f} patch {min(r[5] for r in ok):.1f}-{max(r[5] for r in ok):.1f}"
          f" | pictures/s patch {min(r[7] for r in ok):.1f}-{max(r[7] for r in ok):.1f}, mean {sum(r[7] for r in ok) / len(ok):.1f}")
    d = [r[3] for r in ok]
    print(f"time of the patch against the original in the same steps: {min(d):.1f} to {max(d):.1f} refreshes of 1/60 s")
    for r in rows:
        if len(r) <= 4 or r[2] is not None or r[7] < 112:
            print(r if len(r) <= 4 else f"{r[0]} equal {r[1]:.3f} first different step {r[2]}, {r[3]:.0f} refreshes of lead, steps {r[4]:.1f}/{r[5]:.1f} pictures {r[6]:.1f}/{r[7]:.1f} mode {r[8]}")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), sys.argv[3])
        os._exit(0)
    if sys.argv[1] == "one":  # one SCENARIO MESSAGE MODE PRE TAG: with the memory, for repeat.py
        run(int(sys.argv[2]), sys.argv[4], int(sys.argv[3], 16), 1, int(sys.argv[5]), sys.argv[6])
        os._exit(0)
    if sys.argv[1] == "all":
        jobs, ps, t = [(n, m) for n in range(20) for m in ("orig", "patch")], [], time.time()
        while jobs or ps:
            ps = [p for p in ps if p.poll() is None]
            while jobs and len(ps) < int(sys.argv[2] if len(sys.argv) > 2 else 4):
                n, m = jobs.pop(0)
                ps.append(subprocess.Popen([sys.executable, __file__, "run", str(n), m]))
            time.sleep(1)
        print(f"{time.time() - t:.0f} s")
    report()
