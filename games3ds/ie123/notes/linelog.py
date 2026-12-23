"""How a player walks a line drawn with the stylus: one row per VBlank for the players that have a line (and the ball's
carrier), and a summary of every stand-still. Same touches (carry.py) on the original and on a build.

    [IE_HZ120=1 IE_INTERP120=1] EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=1|2 linelog.py <rf state> <VBlanks at 60> <touch.json> <orig|patch> [--rows a-b]
        [--shift n]   touches n VBlanks (of this run) later: the stylus against the 1/30 s step

Times in 1/60 s. Per line: made (first point), first move after it, points, walked until, left when.  IE1 only.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    os.environ.setdefault("IE_SAVEDIR", "save")
    m = int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    import fidelity
    from ie import DRAWS, make_emu, put_words
    from patch60 import FINE
    g, w = fidelity.A["1"], {}
    if a[3] == "patch":
        import even120
        w = even120.words("1")
    e = make_emu(a[0])
    put_words(e, {**w, **{x: 0x222 for x in DRAWS}})
    if w:
        e.write(0x42F5A0, 0, 4)
    t = json.load(open(a[2]))
    sh = int(opt("--shift", "0"))
    ra, rb = [int(x) for x in opt("--rows", "0-0").split("-")]
    tab = e.read(g["mgr"] + g["tab"])
    ps = [e.read(tab + 8 + 4 * i) for i in range(11)]
    lines, still, prev, run = [], [], {}, {}
    for f in range(int(a[1]) * m):
        k = (f - sh) // m
        e.touch = tuple(t[k]) if 0 <= k < len(t) and t[k] else None
        e.step(None)
        if w and f < 1:
            e.write(FINE, 0, 4)
            e.write(FINE + 8, 0, 4)
        ph, o = e.read(g["proc"] + 0xC, "u8"), e.read(g["ball"] + 0x48, "s32")
        for i, p in enumerate(ps):
            if not p:
                continue
            x, y = e.read(p + 0xC0, "s32") / 4096, e.read(p + 0xC4, "s32") / 4096
            ix, n = e.read(p + 0x178, "u8"), e.read(p + 0x179, "u8")
            q = prev.get(i)
            if q:
                moved = (x, y) != q[:2]
                if n and not q[3]:
                    lines.append(dict(who=i, ball=o == i, made=f / m, first=None, points=n, gone=None, ends=None))
                L = next((z for z in reversed(lines) if z["who"] == i and z["gone"] is None), None)
                if L:
                    L["points"] = max(L["points"], n)
                    if moved and L["first"] is None:
                        L["first"] = f / m
                    if not n:
                        L["gone"] = f / m
                # stand-stills of a player who has a line or the ball, in live play
                if moved or ph != 4:
                    if run.get(i, 0) > 4 * m:
                        still.append((i, round((f - run[i]) / m, 1), round(run[i] / m, 1), q[5]))
                    run[i] = 0
                elif n or o == i:
                    run[i] = run.get(i, 0) + 1
            if ra <= f / m < rb and (n or o == i):
                print(f / m, "touch", e.touch, "player", i, "ball" if o == i else "", f"{x:.2f} {y:.2f}", f"point {ix} of {n}",
                      "phase", ph, "speed", e.read(p + 0xF8, "s32"), "state", e.read(p + 0xFC, "u16"))
            prev[i] = (x, y, ix, n, ph, o == i)
    for L in lines:
        print("line", L)
    print("stand-stills (player, from, length, has the ball):", still)


if __name__ == "__main__":
    main()
