"""delay.py KEY[@keys held before] state...: first refresh with another picture after a press, for 8 moments, original and codes."""
from lib import *
def one(st, new, key, held):
    r, n, out = 2 if new else 1, 14 * (2 if new else 1), []
    def go(at):
        m, p = machine(st, new), []
        m.f(wm.keys(held), n=40 * r)
        for i in range(n):
            m.f(wm.keys(held) | (wm.keys(key) if i >= at else 0)); p.append([s.copy() for s in m.screens()])
        return p
    base = go(n)
    for at in range(2, 2 + 2 * r):
        p = go(at); d = [next((i for i in range(n) if (p[i][j] != base[i][j]).any()), None) for j in (0, 1)]
        d = [x for x in d if x is not None]
        out.append(round((min(d) - at + 1) * 1000 / 60 / r, 1) if d else None)
    return out
if __name__ == "__main__":
    for st in sys.argv[2:]:
        for key in sys.argv[1].split(","):
            k, _, h = key.partition("@")
            print(st, key, "original", one(st, False, k, h), "codes", one(st, True, k, h), flush=True)
