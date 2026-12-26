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


def run(n, mode):
    from aa4 import AA4
    g = AA4(f"sv{n}{mode}", fps=60 if mode == "orig" else 120)
    m, total = 0x80, 1
    while m < 0x80 + total:
        g.load("out/aa4/episel.st", patch=mode != "orig")
        g.jump(n, m)
        log, c0 = [], None
        for i in range(STEPS + 600):
            c = g.read(COUNT)
            on = g.read(SCR + 0x4A, "u16") == m and g.read(0x3DEA45, "u8") == n
            if c0 is None and on and g.read(0x3DE8FD, "u8") == 1:
                # loads end some steps sooner or later: same step number and same random seed for both runs from here
                g.write(COUNT, 0x10000)
                g.write(0x3DEA08, 0x1234, 2)
                c0 = c = 0x10000
                total = g.messages()
            if c0 is None and i > 700:
                break
            k = "A" if c0 and (c - c0) % 15 < 3 else None
            g.step(k)
            if c0 is None:
                continue
            d = g.read_bytes(COUNT, 0x1600)
            log.append((g.read(COUNT), g.read(PRES), d[8:12], g.read(SCR + 0x4A, "u16"), g.read(SCR + 0xC), state(d)))
            if len(log) >= STEPS:
                break
        pickle.dump(log, open(f"{OUT}/{n:02d}_{m:02x}_{mode}.pkl", "wb"))
        m += 1


def report():
    rows = []
    for f in sorted(glob.glob(f"{OUT}/*_orig.pkl")):
        q = f.replace("orig", "patch")
        if not os.path.exists(q):
            continue
        o, p = (pickle.load(open(x, "rb")) for x in (f, q))
        name = os.path.basename(f)[:5]
        if len(o) < 100 or len(p) < 100:
            rows.append((name, "did not start", len(o), len(p)))
            continue
        P = {e[0]: e[5] for e in p}
        common = [e for e in o if e[0] in P]
        same = sum(e[5] == P[e[0]] for e in common)
        seq = lambda L: [x for i, x in enumerate([(e[3], e[4]) for e in L]) if not i or (L[i - 1][3], L[i - 1][4]) != x]
        so, sp = seq(o), seq(p)
        k = min(len(so), len(sp))
        order = next((i for i in range(k) if so[i] != sp[i]), k)
        sps = lambda L, j: (L[-1][j] - L[0][j]) * 60 / (len(L) - 1)
        rows.append((name, same / len(common), order, k, sps(o, 0), sps(p, 0), sps(o, 1), sps(p, 1), o[-1][2].hex()))
    ok = [r for r in rows if len(r) > 4]
    eq = [r for r in ok if r[1] == 1]
    print(f"places {len(rows)}, started {len(ok)}, game memory equal in every step {len(eq)}")
    print(f"steps/s original {min(r[4] for r in ok):.1f}-{max(r[4] for r in ok):.1f} patch {min(r[5] for r in ok):.1f}-{max(r[5] for r in ok):.1f}"
          f" | pictures/s patch {min(r[7] for r in ok):.1f}-{max(r[7] for r in ok):.1f}, mean {sum(r[7] for r in ok) / len(ok):.1f}")
    for r in rows:
        if len(r) <= 4 or r[1] < 1 or r[7] < 112:
            print(r if len(r) <= 4 else f"{r[0]} equal {r[1]:.3f} script {r[2]}/{r[3]} steps {r[4]:.1f}/{r[5]:.1f} pictures {r[6]:.1f}/{r[7]:.1f} mode {r[8]}")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), sys.argv[3])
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
