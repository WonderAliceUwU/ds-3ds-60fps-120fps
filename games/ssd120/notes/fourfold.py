"""Looks in the whole memory for anything that goes 4 times as fast with the codes: what the other tests do not think of.

    python games/ssd120/notes/fourfold.py L60_1,L05_1 ["RIGHT*40 _*20"]

Every word is read at the end of each step. Those that move steadily in both, 3 to 5 times as far with the codes, are listed.
Known and harmless: 0214C2DC and its copies in the objects, the stamp of the last question about collisions (one more in each)."""
import sys
from multiprocessing import get_context

import numpy as np

from play_stats import COUNTER, ROOT
from wm import M, keys

N = 48


def run(a):
    st, p, route = a
    state = st if "/" in st else f"{ROOT}/out/ssd120/st/{st}.mln"
    m = M("ssd120", refresh=1 + p, arm9=4, state=state, codes=f"{ROOT}/games/ssd120/codes.txt" if p else None)
    m.f(0, n=12 * (1 + p))
    first, out, last = m.r(COUNTER), [], -1
    ks = [k for x in route.split() for k, n in [x.split("*")] for _ in range(int(n))] + ["_"] * N
    while (i := m.r(COUNTER) - first) < N:
        if i != last and i % 4 == 0:
            out.append(np.frombuffer(m.ram.tobytes(), "<i4").copy())
        last = i
        m.f(0 if ks[i] == "_" else keys(ks[i]))
    return np.array(out[:N // 4])


def steady(x):
    """Way made, where it is always the same way: at least 6 of the 11 differences and none against."""
    d = np.diff(x.astype(np.int64), axis=0)
    ok = ((d > 0).sum(0) >= 6) & ((d < 0).sum(0) == 0) | ((d < 0).sum(0) >= 6) & ((d > 0).sum(0) == 0)
    return np.where(ok, d.sum(0), 0)


def one(st, o, c):
    a, b = steady(o).astype(float), steady(c).astype(float)
    with np.errstate(all="ignore"):
        q = b / a
    hit = np.where((a != 0) & (q > 3) & (q < 5) & (np.abs(a) < 1 << 28))[0]
    slow = np.where((a != 0) & (np.abs(q) < .6) & (np.abs(a) < 1 << 28))[0]
    print(st, "steady words", int((a != 0).sum()), "| about 4 times:", len(hit), "| slower or not steady:", [f"{0x02000000 + 4 * int(i):08X}" for i in slow[:12]])
    for i in hit[:30]:
        print(f"   {0x02000000 + 4 * int(i):08X}  {o[0][i]} .. {o[-1][i]} | {c[0][i]} .. {c[-1][i]}")


if __name__ == "__main__":
    S, route = sys.argv[1].split(","), sys.argv[2] if len(sys.argv) > 2 else "_*1"
    with get_context("spawn").Pool(4) as pool:
        r = pool.map(run, [(s, p, route) for s in S for p in (0, 1)])
    for i, s in enumerate(S):
        one(s, r[2 * i], r[2 * i + 1])
