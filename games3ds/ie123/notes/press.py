"""One press, how many answers? Presses a button in a dialog for different times, starting on every VBlank of a 1/30 s step,
and prints how the text went on: the boxes opened, and when (1/60 s after the press).

    [IE_HZ120=1 IE_INTERP120=1] press.py <state> <orig|patch> <wait> [--game 2] [--key A | --touch x:y] [--old3ds] [--lens 2,4,8,12]
        [--n 100] [--repeat 1] [--phases 0,1]    under EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=1|2 BENCH_CPU=100
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    from ie import make_emu
    from patch60 import FINE
    game, m, wait, n = opt("--game", "1"), int(os.environ.get("EMU3DS_VBLANK_MULT", "1")), int(a[2]), int(opt("--n", "100"))
    w = {}
    if a[1] == "patch":
        import even120
        w = even120.words(game)
    e = make_emu(a[0], new3ds="--old3ds" not in a)
    box = [int(x) for x in opt("--box", "330,476,45,350").split(",")]       # y0,y1,x0,x1 of the text in the picture
    touch = tuple(int(x) for x in opt("--touch").split(":")) if "--touch" in a else None

    def ink():
        d, wd, h, p = e.fb
        im = np.frombuffer(d, np.uint8).reshape(h, p)[box[0]:box[1], box[2] * 4:box[3] * 4].reshape(-1, 4)
        return int((im[:, :3].min(1) > 200).sum())

    for ln in [int(x) for x in opt("--lens", "2,4,8,12").split(",")]:
        for ph in [int(x) for x in opt("--phases", ",".join(map(str, range(2 * m)))).split(",")]:
            e.load_state(a[0])
            for x, v in w.items():
                if e.host(x):
                    e.write(x, v, 4)
            if w:
                e.write(0x42F5A0, 0, 4)
            s, on = [], wait * m + ph
            gap = int(opt("--gap", "40")) * m
            for f in range((wait + n) * m):
                k = f - on
                down = 0 <= k < gap * int(opt("--repeat", "1")) and k % gap < ln * m
                e.touch = touch if down else None
                e.step(opt("--key", "A") if down and not touch else None)
                if w and f < 1:
                    e.write(FINE, 0, 4)
                    e.write(FINE + 8, 0, 4)
                s.append(ink())
            opened = [f for f in range(on, len(s)) if s[f] < 0.5 * s[f - 1] and s[f - 1] > 60]
            t = [round((f - on) / m, 1) for f in opened]
            print(f"{a[1]} mult {m} held {ln * 1000 // 60:3} ms phase {ph / m:3}: {len(t)} new boxes at {t}  ink "
                  + " ".join(str(x) for x in s[on::10 * m]), flush=True)


if __name__ == "__main__":
    main()
