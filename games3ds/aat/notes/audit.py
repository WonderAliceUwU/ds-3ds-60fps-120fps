"""What the patch mixes and what it does not, read from its own copies in every step of every message.
    audit.py all SET [JOBS] | audit.py report SET [CAUSE] | audit.py states "KEYS as dual.py" STATE...     (SET as in survey.py)
Causes: jump / turn (moved too far for a mix), frame (another drawing), uv (same drawing sheet, slides too far), born (not in the last step),
alpha / colour (mixed, but it changes a lot in one step: a cut, not a fade), camera, model, fade."""
import collections
import os
import pickle
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/aat/notes")
VARP, COUNT = 0x555FF4, 0x3B1A28
CAP = 512
OUT = "out/aat/audit"
Q = np.dtype([("quad", "<u4"), ("ser", "<u4"), ("scene", "<u4"), ("a", "<u4"), ("dx", "<f4"), ("dy", "<f4"), ("pad", "<u4", 2), ("tex", "<u4"),
              ("v", "<f4", (4, 9)), ("m", "<f4", (3, 4)), ("tail", "<u4", 4), ("prio", "<u4"), ("col", "u1", 4), ("al", "<f4")])
assert Q.itemsize == 256


def opacity(q):
    return float(q["al"] * q["col"][3] / 255 * q["v"][:, 6].max())


def tint(q):
    return tuple(int(x) for x in q["v"][:, 3:6].max(0) * q["col"][:3])


def look(A, B, pa, ev, where):
    if not B["a"].any():
        ev.append(("late", 0, 0, 0, 0.0, 0.0, where))  # the step came late (a load): no picture in between
        return
    ia = {(int(q["scene"]) & 0x7FFFFFFF, int(q["ser"])): i for i, q in enumerate(A)}
    for q in B:
        sc = int(q["scene"]) & 0x7FFFFFFF
        k = (sc, int(q["prio"]))
        shown = q["al"] > 0.02 and q["v"][:, 6].max() > 0.02 and q["col"][3] > 4
        if not shown:
            continue
        if q["a"] == 0:
            i = ia.get((sc, int(q["ser"])))
            if i is not None and abs(opacity(q) - opacity(A[i])) > .59:
                ev.append(("cut", *k, int(q["tex"]), opacity(A[i]), opacity(q), where))
                continue
            if i is None:
                ev.append(("born", *k, int(q["tex"]), float(q["al"]), 0.0, where))
                continue
            a = A[i]
            d = q["m"] - a["m"]
            same = a["tex"] == q["tex"]
            dx, dy = float(d[0, 3]), float(d[1, 3])
            if same:
                dx, dy = dx + float(q["v"][0, 0] - a["v"][0, 0]), dy + float(q["v"][0, 1] - a["v"][0, 1])
            ev.append(("turn" if abs(d[:, :2]).max() > 0.35 else "jump", *k, int(q["tex"]), dx, dy, where))
            continue
        a = A[((int(q["a"]) & ~1) - pa) // 256]
        duv = abs(q["v"][:, 7:9] - a["v"][:, 7:9]).max()
        if not q["a"] & 1:
            if a["tex"] != q["tex"]:
                ev.append(("frame", *k, int(q["tex"]), 0.0, 0.0, where))
            elif duv > 0:
                ev.append(("uv", *k, int(q["tex"]), float(q["v"][0, 7] - a["v"][0, 7]), float(q["v"][0, 8] - a["v"][0, 8]), where))
        da = max(abs(float(q["al"] - a["al"])), abs(int(q["col"][3]) - int(a["col"][3])) / 255, float(abs(q["v"][:, 6] - a["v"][:, 6]).max()) if q["a"] & 1 else 0)
        if da > 0.2:
            ev.append(("alpha", *k, int(q["tex"]), opacity(a), opacity(q), tint(a), tint(q), where))
        dc = max(abs(q["col"][:3].astype(int) - a["col"][:3]).max() / 255, float(abs(q["v"][:, 3:6] - a["v"][:, 3:6]).max()) if q["a"] & 1 else 0)
        if dc > 0.2:
            ev.append(("colour", *k, int(q["tex"]), opacity(a), opacity(q), tint(a), tint(q), where))


def copies(g, V, ev, where):
    """the patch's copies of the last step and of this one: False if they are not complete"""
    pa, pb, na, nb = g.read(V), g.read(V + 4), g.read(V + 8), g.read(V + 12)
    if not (0 < na <= CAP and 0 < nb <= CAP):
        return
    if nb == CAP:
        ev.append(("full", 0, 0, 0, 0.0, 0.0, where))
    look(np.frombuffer(g.read_bytes(pa, na * 256), Q), np.frombuffer(g.read_bytes(pb, nb * 256), Q), pa, ev, where)
    vc = g.read(V + 16)
    C = np.frombuffer(g.read_bytes(vc, 0x600), "<f4").reshape(2, 8, 24)
    I = C.view("<u4")
    for k in range(8):
        if I[0, k, 22] == I[1, k, 22] and I[1, k, 22] and (C[0, k, :22] != C[1, k, :22]).any():
            d = float(abs(C[0, k, :22] - C[1, k, :22]).max())
            ev.append(("camera" if d > 24 else "camera_ok", k, 0, 0, d, 0.0, where))
    F = np.frombuffer(g.read_bytes(V + 32, 64), "<f4").reshape(2, 2, 4)
    for k in range(2):
        d = float(abs(F[0, k, 3] - F[1, k, 3]))
        if d:
            ev.append(("fade" if d > .2 else "fade_ok", k, 0, 0, float(F[0, k, 3]), float(F[1, k, 3]), where))
    models(g, (g.read(V + 104), g.read(V + 112)), (g.read(V + 108), g.read(V + 116)), where, ev)


def run(which, todo, steps):
    """every step of every scene, with the bot of survey.py"""
    from aat import AAT
    import pool
    import survey
    g = AAT(f"au{which}{os.getpid()}", fps=120)
    for i in todo:
        gm, sc, m = survey.places(which)[i]
        pool.at(i)
        g.load(f"out/aat/episel{gm}.st", patch=True)
        g.bot()
        ev, most = [], 0
        cnt = [0]
        g.mult = 1
        if not survey.enter(g, gm, sc, m, 2):
            continue
        V, last, t, n = g.read(VARP), None, 0, 0
        while n < steps and t < steps * 3:
            if not survey.alive(g):
                break
            t += 1
            pb = g.read(V + 4)
            if pb != last:
                last, n = pb, n + 1
                most = max(most, g.read(V + 12))
                copies(g, V, ev, (f"{gm}_{sc}", m, n))
        pickle.dump((n, ev, most), open(f"{OUT}/{which}_{gm}_{sc:02d}_{int(m * 100 if m < 1 else m):02x}.pkl", "wb"))
    os._exit(0)


def models(g, a, b, where, ev):
    """the same tests as the patch: moved over 5 units, or turned over 0.3 of its size"""
    def rec(p, e):
        D = {}
        while p < e:
            w = np.frombuffer(g.read_bytes(p, 16), "<u4")
            D[int(w[1]), int(w[0])] = np.frombuffer(g.read_bytes(p + 16, 48 * (int(w[2]) + 2)), "<f4").reshape(-1, 3, 4)
            p += 0x70 + 48 * int(w[2])
        return D
    A, B = rec(*a), rec(*b)
    for k, y in B.items():
        x = A.get(k)
        if x is None or x.shape != y.shape:
            ev.append(("model_born", 0, 0, k[1], 0.0, 0.0, where))
        elif (x != y).any():
            far = float(abs(x - y)[:, :, 3].sum(1).max())
            turn = float((abs(x - y)[:, :, :3].sum((1, 2)) / (abs(y)[:, :, :3].sum((1, 2)) + 1e-9)).max())
            ev.append(("model_no" if far > 5 or turn > .3 else "model_ok", 0, 0, k[1], far, turn, where))


def states(script, names):
    from aat import AAT
    from dual import parse
    sc = parse(script)
    g = AAT("aus" + names[0], fps=120)
    for st in names:
        g.mult = 2
        g.load(f"out/aat/{st}.st", patch=True)
        g.go(3)
        V = g.read(VARP)
        g.mult, last, ev, cnt, most = 1, None, [], 0, 0
        for k, t, a in sc:
            g.touch, g.stick = t, a
            for _ in (0, 1):
                g.step(k)
                pb = g.read(V + 4)
                if pb != last:
                    last, cnt = pb, cnt + 1
                    most = max(most, g.read(V + 12))
                    if cnt > 3:
                        copies(g, V, ev, (st, 0, cnt))
        pickle.dump((cnt, ev, most), open(f"{OUT}/st_{st}.pkl", "wb"))
    os._exit(0)


def report(which, only=None):
    T, steps, most = collections.defaultdict(list), 0, 0
    for f in sorted(x for x in os.listdir(OUT) if x.startswith(which + "_")):
        cnt, ev, m = pickle.load(open(f"{OUT}/{f}", "rb"))
        steps, most = steps + cnt, max(most, m)
        for e in ev:
            T[e[0]].append(e)
    print("steps", steps, "most quads in a step", most, "of", CAP)
    for c, L in T.items():
        if only and c != only:
            continue
        # streak: the same thing in the step before too: movement that stays at 60, not a single event
        S = {(e[1], e[2], e[-1]) for e in L}
        run_ = [e for e in L if (e[1], e[2], (*e[-1][:2], e[-1][2] - 1)) in S]
        print(f"{c}: {len(L)} times, in {len({e[-1] for e in L})} steps, {len({e[-1][:2] for e in L})} messages; going on from the step before {len(run_)}")
        g = collections.Counter((e[1], hex(e[2])) for e in run_)
        for k, x in g.most_common(12 if only else 4):
            r = [e for e in run_ if (e[1], hex(e[2])) == k]
            print("   ", k, x, [(round(e[4], 3), round(e[5], 3), e[-1]) for e in r[:: max(1, len(r) // 4)]][:4])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    if a[1] == "run":
        run(a[2], [int(x) for x in a[3].split(",")], 900 if a[2] == "first" else 400)
    if a[1] == "states":
        states(a[2], a[3:])
    if a[1] == "all":
        n = int(a[3]) if len(a) > 3 else 4
        import pool
        import survey
        pool.run(lambda L: [sys.executable, __file__, "run", a[2], ",".join(map(str, L))], len(survey.places(a[2])), n)
    report(a[2], a[3] if a[1] == "report" and len(a) > 3 else None)
