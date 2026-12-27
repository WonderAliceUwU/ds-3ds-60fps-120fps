"""One message many times, two at once: the original in several moments, the patch in several moments, and any other build.
    repeat.py SCENARIO MESSAGE [OTHER.ips]     each run against the first of the original: steps whose memory differs, and which words"""
import os
import pickle
import subprocess
import sys

import numpy as np

n, m = int(sys.argv[1]), sys.argv[2]
T = int(os.environ.get("TIMES", 4))
RUNS = [("orig", i, None) for i in range(T)] + [("patch", i, None) for i in range(T)] + [("patch", i, x) for x in sys.argv[3:] for i in range(min(T, 3))]
S = "games3ds/aa4/notes/survey.py"
f = lambda k: f"out/aa4/survey/{n:02d}_{m}_{RUNS[k][0]}_r{k}.pkl"
jobs, ps = list(range(len(RUNS))), []
while jobs or ps:
    ps = [p for p in ps if p.poll() is None]
    while jobs and len(ps) < 2:
        k = jobs.pop(0)
        mode, pre, ips = RUNS[k]
        e = dict(os.environ, **({"AA4_IPS": ips} if ips else {}))
        ps.append(subprocess.Popen([sys.executable, S, "one", str(n), m, mode, str(pre), f"_r{k}"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    if ps:
        ps[0].wait()


def words(d):
    w = np.frombuffer(d[4:], "<u4").copy()
    w[(w >= 0x30000000) & (w < 0x33900000)] = 0
    return w


O = {e[0]: e for e in pickle.load(open(f(0), "rb"))}
for k, (mode, pre, ips) in enumerate(RUNS):
    P = {e[0]: e for e in pickle.load(open(f(k), "rb"))}
    both = sorted(set(O) & set(P))
    bad = [c for c in both if O[c][5] != P[c][5]]
    w = {}
    for c in bad:
        for i in np.nonzero(words(O[c][7]) != words(P[c][7]))[0]:
            w.setdefault(int(i), []).append(c - both[0])
    print(mode, "wait", pre, ips or "", "steps", len(both), "different", len(bad), "first", bad[0] - both[0] if bad else None,
          sorted(((hex(0x3DE8F8 + 4 * i), len(v), v[0]) for i, v in w.items()), key=lambda x: x[2])[:6], flush=True)
    os.remove(f(k)) if k else None
