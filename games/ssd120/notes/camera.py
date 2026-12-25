"""The camera along the same route in the original and with the codes, step by step, in every map.

    JOBS=6 python games/ssd120/notes/camera.py 1-91

"Look" is what the camera adds to the place of Spider-Man (look ahead, up and down, height): 8 numbers of its data, compared at the
end of each step, the codes up to 1 step before or after (a button acts up to a step sooner)."""
import os
import sys
from multiprocessing import get_context

from play_stats import COUNTER, ROOT
from wm import M, events, exec_on, hooks_off, keys

ROUTE = "_*10 RIGHT*30 LEFT*30 _*20 B*8 _*30 DOWN*20 _*10 UP*20 _*10"
s32 = lambda v: v - (1 << 32) if v >> 31 else v


def run(a):
    where, p = a
    m = M("ssd120", refresh=1 + p, arm9=4, state=f"{ROOT}/out/ssd120/st/L{where:02d}_1.mln", codes=f"{ROOT}/games/ssd120/codes.txt" if p else None)
    hooks_off()
    exec_on(0x0205FE44)
    m.f(0, n=6 * (1 + p))
    e = events()
    hooks_off()
    if not len(e):
        return None
    d, first, out = int(e[-1]["r0"]), m.r(COUNTER), {}
    route = [k for x in ROUTE.split() for k, n in [x.split("*")] for _ in range(int(n))]
    while (i := m.r(COUNTER) - first) < len(route):
        out[i] = [s32(m.r(d + 0xC + 4 * j)) / 4096 for j in range(8)]      # the last picture of each step stays
        m.f(0 if route[i] == "_" else keys(route[i]))
    return out


if __name__ == "__main__":
    a, b = (sys.argv[1] + "-" + sys.argv[1]).split("-")[:2]
    maps, same = range(int(a), int(b) + 1), 0
    with get_context("spawn").Pool(int(os.environ.get("JOBS", 6))) as pool:
        r = pool.map(run, [(w, p) for w in maps for p in (0, 1)], chunksize=1)
    for n, w in enumerate(maps):
        o, c = r[2 * n], r[2 * n + 1]
        if not o or not c:
            print(w, "no camera on Spider-Man")
            continue
        worst = max((min(max(abs(x - y) for x, y in zip(o[i], c[j])) for j in (i - 1, i, i + 1) if j in c), i) for i in o)
        if worst[0] < 1.5:
            same += 1
        else:
            i = worst[1]
            print(f"{w}: most apart {worst[0]:.1f} in step {i}; end {[round(x, 1) for x in o[max(o)]]} | {[round(x, 1) for x in c[max(c)]]}")
    print(same, "maps with the same camera (under 1.5 units, of 40-75 of distance)")
