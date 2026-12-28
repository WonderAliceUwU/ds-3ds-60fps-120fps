"""Slow motion, switched on from outside at step 10 of a scene, original against the codes: hero, what is left of it, enemy."""
from traj import *
LEVEL = 0x02034BFC
def go(nme, new):
    st, scr = SC[nme]; seq = script(scr); n = len(seq); m = machine(st, new); lv = [0]; out = []
    s = lambda v: v - (1 << 32) if v >> 31 else v
    def hook(pc, r): lv[0] = r[0]
    def each(k, m):
        if k == 10: m.w(lv[0] + 0x2C, 0); m.w(lv[0] + 0x28, 150); m.w(0x0215B424, m.r(0x0215B424) & ~0xFF | 1)
        out.append([s(m.r(H + 0x298)), s(m.r(H + 0x29C)), m.r(H + 0x388), m.r(lv[0] + 0x28) if lv[0] else 0, m.r(0x0215B424) & 0xFF, s(m.r(0x2306658 + 0x298)), m.r(0x215B3EC)])
    play(m, new, seq, n, each, (LEVEL,), hook); return np.array(out)
for nme in sys.argv[1:]:
    o, p = go(nme, 0), go(nme, 1); d = abs(o - p)
    on = lambda q: np.nonzero(np.diff(q[:, 4]))[0].tolist()
    print(nme, "steps", len(o), "| slow from, to", on(o), on(p), "| hero apart", d[:, 0].max(), d[:, 1].max(), "travel", abs(np.diff(o[:, 0])).sum(), abs(np.diff(p[:, 0])).sum(), "| health", o[-1, 6], p[-1, 6], "| states", [(i, int(o[i, 2])) for i in range(1, len(o)) if o[i, 2] != o[i-1, 2]], [(i, int(p[i, 2])) for i in range(1, len(p)) if p[i, 2] != p[i-1, 2]])
