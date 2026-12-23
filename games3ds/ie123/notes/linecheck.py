"""The line drawn with the stylus against its player and the pitch, on every picture sent (memory, both games' own numbers):
where the line starts on the screen, where the player is shown, where the pitch is shown.

    IE_HZ120=1 IE_INTERP120=1 EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2 linecheck.py <rf state> <VBlanks at 60> <touch.json> [orig|patch] [--rows a-b]
        IE_WORDS1=<words.json> = another build.   IE1 only.

A player is shown at (world position rounded to a DS pixel - camera), moved in quarters by the build; that is taken from
its shadow's sprite element. Prints per picture the gap line start - shadow, and how much it changes between pictures."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    os.environ.setdefault("IE_SAVEDIR", "save")
    m = int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    import fidelity
    from ie import DRAWS, make_emu, put_words
    g, w = fidelity.A["1"], {}
    if a[3] == "patch":
        import even120
        w = even120.words("1")
    import patch60 as P
    ours = w and w.get(0xAB3C78, 0xE58D0004) != 0xE58D0004          # this build's line hooks
    e = make_emu(a[0])
    put_words(e, {**w, **{x: 0x222 for x in DRAWS}})
    t = json.load(open(a[2]))
    ra, rb = [int(x) for x in opt("--rows", "0-0").split("-")]
    tab = e.read(g["mgr"] + g["tab"])
    ps = [e.read(tab + 8 + 4 * i) for i in range(11)]
    s32 = lambda x: e.read(x, "s32")  # noqa: E731
    draw = e.read(e.read(0xB7BEB8))                                 # the line drawer
    view, sprites = e.read(e.read(0xB7A094)), e.read(e.read(0xAC17CC))

    def shadow(i):                                                  # where the pitch view shows player i, DS pixels
        for k in range(22):
            if s32(view + 0x1B4 + 8 * k) == i:
                el = e.read(e.read(sprites + 0x20) + 32 * (e.read(view + 0x1A0) - 1)) + 168 * k
                return s32(el + 0x1C) / 4096 + 8, s32(el + 0x20) / 4096 + s32(view + 0x29C)
        return float("nan"), float("nan")
    slot = lambda p: (p - 0x863ADC0) // 0x188  # noqa: E731
    rows = {}
    for f in range(int(a[1]) * m):
        e.touch = tuple(t[f // m]) if f // m < len(t) and t[f // m] else None
        e.step(None)
        if e.read(g["proc"] + 0xC, "u8") != 4:
            continue
        cam = [s32(0x8609BA8), s32(0x8609BAC)]
        sc = [-s32(P.LINES_AT) / 4096, s32(P.LINES_AT + 4) / 4096] if ours else cam
        n = 0
        for i, p in enumerate(ps):
            if not p or e.read(p + 0x178, "u8") >= e.read(p + 0x179, "u8"):
                continue
            if e.read(p + 0x17C, "u16") & 0x2A != 0x2A:
                continue
            L = draw + n * 0xE50
            n += 1
            if e.read(L + 0xE40) == 0:
                continue
            # start of the line: middle of the first two corners of the first piece
            v = [(s32(L + 8 + 8 * k) / 4096, s32(L + 12 + 8 * k) / 4096) for k in range(2)]
            x, y = (v[0][0] + v[1][0]) / 2 - sc[0], (v[0][1] + v[1][1]) / 2 - sc[1]
            rows.setdefault(i, []).append((f / m, x, y, sc[0], sc[1], *shadow(slot(p)), e.read(P.D2 + 4) & 3))
    for i, r in rows.items():
        r = np.array(r)
        d = np.diff(r, axis=0)
        ok = d[:, 0] < 1.5 / m
        dv = np.hypot(d[:, 1], d[:, 2])[ok]
        ds = np.hypot(d[:, 3], d[:, 4])[ok]
        still = lambda q: f"{(q == 0).mean():.0%} of pictures without a step, longest {q[q < 24].max():.2f} px"  # noqa: E731
        print(f"player {i}: {len(r)} pictures; line start on the screen: {still(dv)}; line's scroll: {still(ds)}")
        gap = np.stack([r[:, 1] - r[:, 5], r[:, 2] - r[:, 6]], 1)
        jit = np.abs(np.diff(gap, axis=0))[ok].max(1)
        print(f"    start of the line - player shown: median {np.median(gap[:, 0]):.2f} {np.median(gap[:, 1]):.2f}; changes from one picture to the "
              f"next by over 0.6 px: {(jit > .6).sum()} of {len(jit)}, largest {np.sort(jit)[-3:].round(2)}")
        for q in r:
            if ra <= q[0] < rb:
                print("  ", *(f"{z:.2f}" for z in q))


if __name__ == "__main__":
    main()
