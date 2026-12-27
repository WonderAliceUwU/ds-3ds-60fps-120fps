"""Quads mixed although their piece of the drawing changes size (the rule for panels that open): who are they, and how far do their corners go?
    grow.py run SCENARIO [STEPS] | grow.py states "KEYS as dual.py" STATE... | grow.py all | grow.py report
`mixed` 0 are the ones that the patch refuses."""
import collections
import glob
import os
import pickle
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/aa4/notes")
import audit
from audit import COUNT, SCR, Q, V

OUT = "out/aa4/grow"


def look(A, B, pa, ev, where):
    for q in B[B["a"] > 1]:
        a = A[((int(q["a"]) & ~1) - pa) // 256]
        if a["tex"] != q["tex"] or q["al"] < .02 or q["v"][:, 6].max() < .02:
            continue
        duv = abs(q["v"][:, 7:9] - a["v"][:, 7:9])
        if not (0 < duv.max() <= .25) or (duv[0].max() and duv.max() > 1 / 64):
            continue
        # corners that show another place of the drawing: how far have they gone (with the matrix, in both senses added)?
        go = abs(q["v"][:, :2] - a["v"][:, :2]).sum(1)
        size = [tuple(int(x) for x in np.ptp(z["v"][:, :2], axis=0)) for z in (a, q)]
        ev.append((int(q["prio"]), (int(q["scene"]) & 0x7FFFFFFF, int(q["ser"])), int(q["a"]) & 1, round(float(go[duv.max(1) > 0].max()), 1), round(float(duv.max()), 3), *size, where))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[1] in ("run", "states"):
        audit.look, audit.OUT = look, OUT  # the same walk, another question
        if a[1] == "run":
            audit.run(int(a[2]), int(a[3]) if len(a) > 3 else 900)
        if a[1] == "states":
            os.makedirs(OUT + "_st", exist_ok=True)
            audit.states(a[2], a[3:])
        os._exit(0)
    if a[1] == "all":
        jobs, ps = list(range(20)), []
        while jobs or ps:
            ps = [p for p in ps if p.wait() and False]
            while jobs and len(ps) < 2:
                ps.append(subprocess.Popen([sys.executable, __file__, "run", str(jobs.pop(0))]))
    T = collections.defaultdict(list)
    for f in glob.glob(OUT + "*/*.pkl"):
        d = pickle.load(open(f, "rb"))
        for e in (d[1] if isinstance(d, tuple) else d):
            if len(e) == 8:
                T[e[0]].append(e)
    for p, L in sorted(T.items()):
        S = {(e[1], e[-1]) for e in L}
        on = sum((e[1], (*e[-1][:-1], e[-1][-1] - 1)) in S for e in L)
        h = collections.Counter(int(e[3]) for e in L if e[2])
        print(hex(p), len(L), "mixed", sum(e[2] for e in L), "going on", on, "px of the mixed", sorted(h.items())[:24], [e[3:] for e in L[:: max(1, len(L) // 3)]][:3])
