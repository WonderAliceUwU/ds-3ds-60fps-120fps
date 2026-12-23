"""Every flat picture a match sends (pitch, ball, cursors, names, shadows, lines, gauges, lettering), element by element: on how many
of the pictures its place, its shape on the sheet (animation) or its colour changes. Read from the vertices in the command
lists, so it also covers what the software renderer does not show.

    EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=1|2 [IE_HZ120=1 IE_INTERP120=1] quadlog.py <rf state> <VBlanks at 60> <touch.json|-> orig|patch
        [--game 2] [--from N] [--keys "<hz120 script>"] [--out rows.pickle] [--phase N]     (N: only while the match process is there)

An element = one texture and one place on it, in the order sent. move: pictures with a new place / pictures it could have moved in
(those between its first and last move); longest step in DS pixels x 1.25; anim, colour: changes per second."""
import hashlib
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def quads(e, ds, names={}):
    """-> [(screen, texture, xy (4, 2) in pixels, colour (4, 4), uv (4, 2))]"""
    out = []
    for d in ds:
        u = d["u"]
        if d["fmt"][3] >> 16 != 0x3024 or d["n"] < 4 or np.abs(u[3] - [0, 0, 0, 1]).max() > 1e-6:    # flat view only
            continue
        a, n = d["base"] + d["off"] - 0x20000000 + 0x14000000, min(d["n"], 64)
        if not e.host(a) or not e.host(a + 36 * n - 1):
            continue
        v = np.frombuffer(e.read_bytes(a, 36 * n), np.float32).reshape(n, 9)
        c = u[0:4] @ (np.vstack([u[4:7], [0, 0, 0, 1]]) @ (u[8:12] @ np.vstack([v[:, :3].T, np.ones(n)])))
        w = 400 if abs(u[1][0]) < .0056 else 320
        x = d["tex"] - 0x20000000 + 0x14000000                      # double-buffered textures: named by what is in them
        t = hashlib.md5(e.read_bytes(x, 1024)).hexdigest()[:6] if e.host(x) and e.host(x + 1023) else "?"
        names.setdefault(t, d["tex"])
        out.append(("top" if w == 400 else "bottom", t, np.stack([(1 - c[1]) * w / 2, (1 - c[0]) * 120], 1), v[:, 3:7].copy(), v[:, 7:9].copy()))
    return out


def main():
    a = sys.argv[1:]
    if a[0] == "--read":                                # a file made with --out: quadlog.py --read <rows.pickle> <mult>
        import pickle
        return report(pickle.load(open(a[1], "rb")), int(a[2]))
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    game, m = opt("--game", "1"), int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    os.environ.setdefault("IE_SAVEDIR", "save" if game == "1" else "save_ie2_1212")
    import even120
    import fidelity
    import gpulog
    from ie import make_emu, put_words, settle
    g = fidelity.A[game]
    e = make_emu(a[0], new3ds=os.environ.get("OLD3DS") != "1")
    settle(e)
    log = gpulog.Log(e)                                 # before put_words: it drops the code already compiled
    put_words(e, even120.words(game) if a[3] == "patch" else {})
    t = json.load(open(a[2])) if a[2] != "-" else []
    keys = None
    if opt("--keys"):
        from hz120 import steps
        keys = steps(opt("--keys"))
    rows, frm, want = [], int(opt("--from", "4")), opt("--phase")
    for f in range(int(a[1]) * m):
        k = f // m
        e.touch = tuple(t[k]) if k < len(t) and t[k] else None
        kk = None
        if keys:
            kk, e.touch = keys[min(k, len(keys) - 1)]
        e.step(kk)
        q = quads(e, log.step())
        ph = e.read(g["proc"] + 0xC, "u8") if e.host(g["proc"]) else 255
        if k >= frm and q and (want is None or ph == int(want)):
            rows.append((f / m, ph, q))
    if opt("--out"):
        import pickle
        pickle.dump(rows, open(opt("--out"), "wb"))
    report(rows, m)


def report(rows, m, least=8):
    live, out, tot, dt = {}, {}, len(rows), (rows[-1][0] - rows[0][0]) / 60 / len(rows)                  # element -> [last xy, colour, uv, [steps]], followed by place
    for i, (_, _, q) in enumerate(rows):
        new = {}
        for fb, tex, xy, c, uv in q:
            w, h = np.ptp(xy[:, 0]), np.ptp(xy[:, 1])
            if abs(w - 36) < 1 and abs(h - 36) < 1:     # players: one sheet per frame of their walk
                tex = "36x36"
            new.setdefault((fb, tex, len(xy)), []).append((xy, c, uv))
        for k, xs in new.items():
            old = [o for o in live.get(k, []) if o["i"] == i - 1]
            o = out.setdefault(k, dict(n=0, els=[], pics=0))
            o["pics"] += 1
            o["n"] = max(o["n"], len(xs))
            pairs = sorted((float(np.abs(p["x"][0] - x[0]).max()) + 5 * float(np.abs(p["x"][2] - x[2]).max()), a, b)
                           for a, p in enumerate(old) for b, x in enumerate(xs))
            ua, ub = set(), set()
            for _, a, b in pairs:
                if a in ua or b in ub:
                    continue
                ua.add(a), ub.add(b)
                p, x = old[a], xs[b]
                p["s"].append(float(np.abs(p["x"][0] - x[0]).max()))
                p["an"] += np.abs(p["x"][2] - x[2]).max() > 1e-4
                p["co"] += np.abs(p["x"][1] - x[1]).max() > 1e-3
                p.update(x=x, i=i)
            for b, x in enumerate(xs):
                if b not in ub:
                    p = dict(x=x, i=i, s=[], an=0, co=0)
                    old.append(p), o["els"].append(p)
            live[k] = old
    print(f"{tot} pictures, {tot / max(1e-9, (rows[-1][0] - rows[0][0]) / 60):.0f} per second")
    print("screen texture vertices  at once  seen   moves in           longest  anim/s colour/s  last place and size")
    for (fb, tex, nv), o in sorted(out.items()):
        mv = al = an = co = 0
        far = 0.
        for p in o["els"]:
            s = np.array(p["s"])
            z = np.nonzero(s > .02)[0]
            if len(z) >= least:                         # between its first and last move, but not while it rests (1/6 s)
                g = np.split(z, np.nonzero(np.diff(z) > 10 * m)[0] + 1)
                mv += len(z)
                al += sum(int(y[-1] - y[0] + 1) for y in g)
                far = max(far, float(s[s < 40].max(initial=0)))
            sec = max(1, len(s)) * dt
            if len(s) > 30:
                an, co = max(an, p["an"] / sec), max(co, p["co"] / sec)
        w = o["els"][-1]["x"][0]
        mv = f"{mv}/{al} = {mv / al:.0%}" if al else "-"
        print(f"{fb:6} {tex:8} {nv:3}     {o['n']:4}   {o['pics'] / tot:5.0%}   {mv:18} {far:5.1f}  {an:6.1f} {co:6.1f}    "
              f"{w[:, 0].min():.0f},{w[:, 1].min():.0f} {np.ptp(w[:, 0]):.0f}x{np.ptp(w[:, 1]):.0f}")


if __name__ == "__main__":
    main()
