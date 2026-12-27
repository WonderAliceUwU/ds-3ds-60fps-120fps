"""The same state and the same keys at the same steps, original and patch: is the game's memory the same after each stretch of steps?

    same.py PLACE KEYS STOP[,STOP...] [A] [B]      A, B: orig, orig2, patch, or a number (the patch with the display at that rate); default orig patch
PLACE: a state (.st), or a place to open from out/pl/base.st, as 1200,20010. KEYS: a name of SCRIPTS below. Prints the words that differ by area, and where the biggest groups are."""
import os
import pickle
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/plvpw/notes")
AREAS = ((0x35A000, 0x3C7D00 - 0x35A000), (0x08000000, 0x02800000))


def tap(every=60, hold=4, keys="A"):
    return lambda s: (keys if s % every < hold else None,)


def rnd(seed, touch=.4):
    import random
    r, t = random.Random(seed), []
    keys = ["A"] * 5 + ["B", "UP", "DOWN", "LEFT", "RIGHT", "X", "L", "R", "Y", None, None]

    def f(s):
        while len(t) <= s:
            n = r.choice((3, 5, 10, 25))
            if r.random() < touch:
                x, y, dx, dy = r.randrange(10, 310), r.randrange(10, 230), r.choice((0, 0, 2, -3)), r.choice((0, 0, 2, -2))
                t.extend((None, None, (min(315, max(4, x + dx * i)), min(235, max(4, y + dy * i)))) for i in range(n))
            else:
                k = r.choice(keys)
                st = (r.uniform(-1, 1), r.uniform(-1, 1)) if k is None and r.random() < .5 else None
                t.extend([(k, st, None)] * n)
            t.extend([(None, None, None)] * r.choice((2, 6, 20)))
        return t[s]
    return f


def drag(s):
    """the pen goes round and round without leaving the screen; every two seconds it is lifted"""
    import math
    a = s * .05
    return (None, None, None if s % 120 < 5 else (int(160 + 90 * math.cos(a)), int(120 + 60 * math.sin(a))))


SCRIPTS = {"drag": lambda: drag, "none": lambda: lambda s: (), "a": tap, "a20": lambda: tap(20, 3), "start": lambda: tap(90, 4, "START"), **{f"r{i}": (lambda i=i: rnd(i)) for i in range(100)}}


def dump(g):
    out = {}
    for a, n in AREAS:
        for p in range(a, a + n, 0x10000):
            try:
                out[p] = g.read_bytes(p, 0x10000)
            except ValueError:
                out[p] = b"".join(g.read_bytes(q, 0x1000) if g.host(q) else b"" for q in range(p, p + 0x10000, 0x1000))
                if len(out[p]) != 0x10000:
                    del out[p]
    return out


def opened(g, place):
    """load base.st (patched or not) and ask for a place: "1200,20010" (Bench.goto). A name with .st is a state to load as it is"""
    from pl import Bench
    if place.endswith(".st"):
        return Bench(g)
    b = Bench(g)
    b.goto(*[int(x) for x in place.split(",")])
    return b


def run(state, keys, stops, who, dest):
    from pl import PL
    g = PL(f"same_{os.path.basename(dest)}", fps=60 if who.startswith("orig") or who == "60" else 120)
    g.load(state if state.endswith(".st") else "out/pl/base.st", patch=not who.startswith("orig"))
    b = opened(g, state)
    if who == "orig2":
        g.go(1)
    res = {}
    vb = [0]

    def each():
        vb[0] += 1
    g.each = each

    def at(s):
        res[s] = dump(g)
        res[s]["vb"] = vb[0] / g.mult
        res[s]["clock"] = g.clock()
    ok = b.play(SCRIPTS[keys](), stops, at)
    res["ok"] = ok
    g.shot("end")
    pickle.dump(res, open(dest, "wb"))
    sys.stdout.flush()
    os._exit(0)


# .bss of the display, sound and time: different on purpose or without meaning in the game
NOISE = [(0x361B00, 0x361D00), (0x3624E8, 0x3624F8), (0x363000, 0x363010), (0x36F480, 0x370000), (0x372E00, 0x372F00), (0x3774E0, 0x377500), (0x377930, 0x377970),
         (0x378400, 0x378550), (0x379970, 0x379980), (0x388F00, 0x389100), (0x39F000, 0x3AD000), (0x3C7D00, 0x3C8000)]


def compare(a, b, verbose=True):
    """-> words that differ, leaving out pairs that both look like addresses or clocks"""
    out = []
    for p in sorted(k for k in a if isinstance(k, int) and k in b):
        x, y = np.frombuffer(a[p], "<u4"), np.frombuffer(b[p], "<u4")
        d = np.nonzero(x != y)[0]
        out += [(p + 4 * int(i), int(x[i]), int(y[i])) for i in d]
    return [t for t in out if t[0] > 0x400000 or not any(lo <= t[0] < hi for lo, hi in NOISE)]


if __name__ == "__main__":
    st, keys, stops = sys.argv[1:4]
    stops = [int(x) for x in stops.split(",")]
    who = sys.argv[4:] or ["orig", "patch"]
    if who[0] == "run":
        run(st, keys, stops, who[1], who[2])
    tag = f"{os.path.basename(st).split('.')[0]}_{keys}"
    f = [f"out/pl/same_{tag}_{w}" for w in who]
    [p.wait() for p in [subprocess.Popen([sys.executable, sys.argv[0], st, keys, sys.argv[3], "run", w, x], stdout=subprocess.DEVNULL) for w, x in zip(who, f)]]
    A, B = (pickle.load(open(x, "rb")) for x in f)
    for s in stops:
        if s not in A or s not in B:
            print("step", s, "not reached", s in A, s in B)
            continue
        d = compare(A[s], B[s])
        g = {}
        for p, x, y in d:
            g.setdefault(p >> 12, []).append((p, x, y))
        print(f"SAME {tag} step {s}: {len(d)} words differ in {len(g)} pages; 1/60 s used {A[s]['vb']} {B[s]['vb']}; clocks {A[s]['clock']} {B[s]['clock']}")
        for k, v in sorted(g.items(), key=lambda t: -len(t[1]))[:14]:
            print("   ", hex(k << 12), len(v), [(hex(p), hex(x), hex(y)) for p, x, y in v[:4]])
