"""How everybody but the hero moves and decides, hands off, by whole steps: python enemies.py STEPS state...
Every body that moves (0203B524: body, position; the object starts 0x298 before) in the original at ARM9 x2, the codes, and the original at x1
(what the game differs from itself). Bodies are matched by address, those present from the start and still there: path (units), top speed a
step, decisions (it starts, stops or turns round in x) and the median and longest wait between two of them, in steps."""
from lib import *
MOVE = 0x0203B524


def watch(st, new, n, arm9=None, seq=None):
    m = machine(st, new, arm9); hero = [0]; bodies = {}
    def hook(pc, r):
        if pc == HERO: hero[0] = r[0]
        else: bodies.setdefault(r[1], [])
    def each(k, m):
        for p, t in bodies.items():
            t.append((k, *np.array([m.r(p), m.r(p + 4)], "<u4").view("<i4").tolist()))
    play(m, new, seq or script(f"_*{n}"), n, each, (HERO, MOVE), hook)
    return {p: np.array(t) for p, t in bodies.items() if p - 0x298 != hero[0] and len(t) > n - 60}


def facts(t):
    d = np.abs(np.diff(t[:, 1:3], axis=0)).max(1); d = d[d < 4000]; v = np.diff(t[:, 1]); v = np.sign(np.where(np.abs(v) < 8, 0, v)); c = np.nonzero(np.diff(v))[0]; w = np.diff(c)
    return int(d.sum()), int(np.percentile(d, 99.5)) if len(d) else 0, len(c), int(np.median(w)) if len(w) else 0, int(w.max()) if len(w) else 0


if __name__ == "__main__":
    n = int(sys.argv[1]); T = np.zeros((3, 3))
    for st in sys.argv[2:]:
        r = [watch(st, False, n), watch(st, True, n), watch(st, False, n, 1)]
        for p in sorted(set(r[0]) & set(r[1]) & set(r[2])):
            f = [facts(q[p]) for q in r]
            if max(x[0] for x in f) < 200: continue
            T += [[x[0], x[2], 1] for x in f]
            print(st, f"{p - 0x298:08X}", "path, top, decisions, wait, longest | original", *f[0], "| codes", *f[1], "| original x1", *f[2], flush=True)
        print(st, "bodies", *[len(q) for q in r])
    for a, q in zip(("original", "codes", "original x1"), T): print("ALL", a, "path", int(q[0]), "decisions", int(q[1]), "bodies", int(q[2]))
