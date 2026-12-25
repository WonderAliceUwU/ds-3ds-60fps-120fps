"""Every touch minigame for 9 seconds: tapped to start, its switch taken and dragged about. python minirun.py 1 2 ... 28
Pictures a second of the lower screen while the switch is dragged, steps in the same time, all of the RAM at every step (same
touches by step), and the longest time without a new picture. States from minigames.py."""
from lib import *
import bench120, argparse, random


def switch(st):
    """Where the red switch is after the tap, from the original's lower screen."""
    m = M("sm2120", 1, 2, st)
    for q in TAP: m.f(*q)
    p = wm.rgb(m.screens()[1]).astype(int); red = (p[..., 0] > 150) & (p[..., 1] < 90) & (p[..., 2] < 90); red[:44] = False
    n = np.array([[red[max(0, y - 7):y + 8, max(0, x - 7):x + 8].sum() for x in range(0, 256, 2)] for y in range(0, 192, 2)])
    y, x = np.unravel_index(n.argmax(), n.shape); return int(x) * 2, int(y) * 2, int(n.max())


TAP = [(0, None)] * 12 + [(0, (128, 96))] * 5 + [(0, None)] * 40


def plan(x, y, seed):
    """Drags along each side in turn, 3 pixels a step, let go now and then."""
    r, out, p = random.Random(seed), list(TAP), [x, y]
    while len(out) < 560:
        a, d = r.choice(((0, 3), (0, -3), (1, 3), (1, -3)))
        for _ in range(r.choice((10, 25, 40))):
            p[a] = min(max(p[a] + d, 6), (250, 186)[a]); out.append((0, tuple(p)))
        if r.random() < .15: out += [(0, None)] * 6; p = [x, y]
    return out


def ram(g, a, st, seq):
    """All of the RAM at every step while the minigame lasts. Left out: what the codes write, bench.skip, and the state of the sound
    channels (02161800-02161A80), which the ARM7 writes in its own time and each run reads at another moment of the refresh."""
    keep, runs = np.ones(0x100000, bool), []
    for lo, hi in [tuple(int(v, 16) for v in q.split("-")) for q in g.bench["skip"]] + bench120.written(g.codes) + [(0x02161800, 0x02161A80)]:
        keep[(lo - 0x2000000) // 4:(hi - 0x2000000 + 3) // 4] = False
    for new in (False, True):
        o = []
        bench120.steps(g, a, st, new, [(0, None)] * 8 + seq, 9.2, lambda m, k: len(o) < 520 and o.append((m.ram.view("<u4").copy(), m.r(0x0215B438))))
        runs.append(o)
    seen, bad, n = {}, 0, 0
    for i in range(4, min(map(len, runs))):
        (p, u), (q, v) = runs[0][i], runs[1][i]
        if u != v: return f"the minigame ends at another step ({i}: {u} {v})"
        if u not in (15, 24): break
        d = np.nonzero((p != q) & keep)[0]; n += 1; bad += len(d) > 0
        for w in d: seen[int(w)] = seen.get(int(w), 0) + 1
    return f"RAM compared {n} steps, unequal {bad}" + (f": {len(seen)} words, " + " ".join(f"{0x2000000 + 4 * w:08X}x{c}" for w, c in list(seen.items())[:6]) if seen else "") + (", solved at the same step" if n < 510 else "")


if __name__ == "__main__":
    a = argparse.Namespace(arm9=4, codes=None, itself=None, secs=9); g = Game("sm2120")
    for n in map(int, sys.argv[1:]):
        st = f"mg{n:02d}"; x, y, red = switch(st); seq = plan(x, y, n); r = []
        for new in (False, True):
            m = M(g, 2 if new else 1, 4 if new else 2, st, codes=new); s0 = m.r(0x215D6F4); last = None; still = worst = c = 0
            for i, q in enumerate(seq):
                for _ in range(2 if new else 1):
                    m.f(*q); p = m.screens(); same = last is not None and (p == last).all(); still = still + 1 if same else 0; worst = max(worst, still / (120 if new else 60))
                    c += last is not None and 57 <= i < 357 and (p[1] != last[1]).any(); last = p
            r.append((round(c / 5), m.r(0x215D6F4) - s0, round(worst, 1), m.r(0x215B438))); m.shot(f"{g.out}/run_{st}_{int(new)}.png")
        print(st, f"switch {x},{y} ({red}) | lower screen {r[0][0]} {r[1][0]} | steps {r[0][1]} {r[1][1]} | longest still {r[0][2]} {r[1][2]} | game mode at the end {r[0][3]} {r[1][3]} |", ram(g, a, st, seq), flush=True)
