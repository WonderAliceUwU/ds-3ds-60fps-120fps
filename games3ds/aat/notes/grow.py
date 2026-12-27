"""Quads mixed although their piece of the drawing changes size (the rule for panels that open): who are they?   grow.py run N,N.. | grow.py all | grow.py report"""
import collections
import glob
import os
import pickle
import sys

import numpy as np

sys.path.insert(0, "games3ds/aat/notes")
import audit
import pool
import survey

if sys.argv[1] == "run":
    from aat import AAT
    g = AAT(f"gr{os.getpid()}", fps=120)
    for i in [int(x) for x in sys.argv[2].split(",")]:
        gm, sc, m = survey.places("first")[i]
        pool.at(i)
        g.load(f"out/aat/episel{gm}.st", patch=True)
        g.bot()
        g.mult, ev, last, n, t = 1, [], None, 0, 0
        ok = survey.enter(g, gm, sc, m, 2)
        V = g.read(audit.VARP)
        while ok and n < 900 and t < 2700 and survey.alive(g):
            t += 1
            pb = g.read(V + 4)
            if pb == last:
                continue
            last, n, pa = pb, n + 1, g.read(V)
            A, B = (np.frombuffer(g.read_bytes(p, max(1, g.read(V + k)) * 256), audit.Q) for p, k in ((pa, 8), (pb, 12)))
            for q in B[(B["a"] & 1) == 1]:
                a = A[((int(q["a"]) & ~1) - pa) // 256]
                d = float(abs(q["v"][:, 7:9] - a["v"][:, 7:9]).max())
                if d > 1 / 64:
                    s = [tuple(int(x) for x in np.ptp(z["v"][:, :2], axis=0)) for z in (a, q)]
                    ev.append((int(q["prio"]), int(q["ser"]), n, round(d, 3), *s, (f"{gm}_{sc}", n)))
        pickle.dump(ev, open(f"out/aat/grow/{gm}_{sc:02d}.pkl", "wb"))
    os._exit(0)
if sys.argv[1] == "all":
    os.makedirs("out/aat/grow", exist_ok=True)
    pool.run(lambda L: [sys.executable, __file__, "run", ",".join(map(str, L))], 80, 2)
T = collections.defaultdict(list)
for f in glob.glob("out/aat/grow/*.pkl"):
    for e in pickle.load(open(f, "rb")):
        T[e[0]].append(e)
for p, L in sorted(T.items()):
    S = {(e[1], e[-1]) for e in L}
    on = sum((e[1], (e[-1][0], e[-1][1] - 1)) in S for e in L)
    print(hex(p), len(L), "going on", on, [e[3:] for e in L[:: max(1, len(L) // 3)]][:3])
