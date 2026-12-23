"""The way from play to a duel, to a special move and back: for every stretch between two changes (process state, kind of picture) how
many pictures a second the game sends, how many main-loop passes it makes, what refresh the build asks for, and whether the
screen is black.

    EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=1|2 [IE_HZ120=1 IE_INTERP120=1] transitions.py <rf state> <VBlanks at 60> <touch.json|-> orig|patch|<words.json> 1|2

Pictures: command lists sent (gpulog's hook on the submit call), which is what a player sees change at most."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def light(b):
    """Mean brightness, 0 to 255."""
    return float(np.frombuffer(b, np.uint8).reshape(-1, 4)[::7, :3].mean())


def main():
    st, n, tj, b, game = sys.argv[1:6]
    n, m = int(n), int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    os.environ.setdefault("IE_SAVEDIR", "save" if game == "1" else "save_ie2_1212")
    import even120
    import fidelity
    import gpulog
    import patch60 as P
    from ie import make_emu, put_words, screens, settle
    g = fidelity.A[game]
    e = make_emu(st, new3ds=os.environ.get("OLD3DS") != "1")
    settle(e)
    gpulog.install(e)
    w = {} if b == "orig" else even120.words(game) if b == "patch" else {int(k, 0): v for k, v in json.load(open(b)).items()}
    put_words(e, w)
    if w:                                                   # no VBlank tick kept yet: the first passes would count far too much
        e.write(0x42F5A0, 0, 4)
        e.write(P.FINE, 0, 4)
    t = json.load(open(tj)) if tj != "-" else []
    rows = []
    for f in range(n * m):
        k = f // m
        e.touch = tuple(t[k]) if k < len(t) and t[k] else None
        e.step(None)
        sent = e.read(gpulog.BUF)
        e.write(gpulog.BUF, 0, 4)
        a, z = screens(e)
        ph = (e.read(g["proc"] + 0xC, "u8"), e.read(g["proc"] + 0xD, "u8")) if e.host(g["proc"]) else (255, 0)
        rows.append((f / m, ph, sent > 0, min(e.read(g["delta"]), 9) if e.host(g["delta"]) else 9,
                     e.read(P.FLAG) if w else 0, light(a), light(z)))
    if os.environ.get("ROWS"):                              # every VBlank: time, state, sent, delta, refresh, brightness
        json.dump(rows, open(os.environ["ROWS"], "w"))
    rows = [r[:5] + (r[5] < 2, r[6] < 2) for r in rows]
    out, i = [], 0
    while i < len(rows):                                    # stretches of one process state and one look (black or not)
        j = i
        while j < len(rows) and rows[j][1] == rows[i][1] and rows[j][5:] == rows[i][5:]:
            j += 1
        out.append((i, j))
        i = j
    for i, j in out:
        r = rows[i:j]
        s = (j - i) / m / 60
        gaps, last = [], None
        for x in r:
            if x[2]:
                if last is not None:
                    gaps.append(x[0] - last)
                last = x[0]
        look = ("top black " if r[0][5] else "") + ("bottom black" if r[0][6] else "")
        print(f"{r[0][0]:7.1f}-{r[-1][0]:7.1f} {s:5.2f} s  state {r[0][1][0]:2x}.{r[0][1][1]:02x}  {sum(x[2] for x in r) / s:4.0f} pictures/s  "
              f"longest wait {max(gaps, default=0) / 60:.2f} s  asked {sorted(set(x[4] for x in r))}  {look}")


if __name__ == "__main__":
    main()
