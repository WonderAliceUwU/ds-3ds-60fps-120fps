"""Does a touch prompt answer every tap? From one state, taps of several lengths starting on each pass of an update.
    EMU3DS_VBLANK_MULT=1|2 [OLD3DS=1] tap120.py <state> <x> <y> orig|patch <game> [--wait n60] [--lens a,b,..] [--phases n]
    [--watch n60] [--level q] [--grid | --drag]
--grid: 100 ms taps all over the screen instead; --drag: the finger moves 3 px per 1/60 s from x, y while it is down.
Lengths and phases are in emulated VBlanks (1/60 s at mult 1, 1/120 s at 2). An answer = the bottom screen going, within --watch of
the touch, further than --level times the most it moves by itself without one (mean of the pixels); printed: 1/60 s from the touch to it.
Judged by the picture: after each load of a state the bench needs 10 s to find the game's memory again."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    import numpy as np

    import even120
    import patch60 as P
    from ie import make_emu, put_words, screens

    a = sys.argv[1:]

    def opt(k, d):
        return a[a.index(k) + 1] if k in a else d
    st, x, y, b, g = a[0], int(a[1]), int(a[2]), a[3], a[4]
    m = int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
    wait, watch = int(opt("--wait", "20")) * m, int(opt("--watch", "45")) * m
    lens = [int(q) for q in opt("--lens", "1,2,3,4,6,10,20,40").split(",")]
    phases = range(int(opt("--phases", str(2 * m))))
    e = make_emu(st, new3ds=os.environ.get("OLD3DS") != "1")
    if b == "patch":
        put_words(e, even120.words(g))
        e.write(P.FLAG, 0, 4)
        e.write(P.FINE, 0, 4)
        e.write(P.FINE + 8, 0, 4)

    def pic():
        return np.frombuffer(screens(e)[1], np.uint8).reshape(-1, 4)[::23, :3].astype(int)
    e.run(wait)
    ready = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"tap_{os.getpid()}.st")
    e.save_state(ready)
    ref, own = pic(), 0
    for _ in range(max(phases) + max(lens) + watch):
        e.step(None)
        own = max(own, abs(pic() - ref).mean())
    level = float(opt("--level", "1.5")) * own + 1

    drag = 3 / m if "--drag" in a else 0

    def trial(ph, n, x=x, y=y):
        e.touch = None
        e.load_state(ready)
        e.run(ph)
        for f in range(watch):
            e.touch = (int(x + drag * f), y) if f < n else None
            e.step(None)
            if abs(pic() - ref).mean() > level:
                return f"{(f + 1) / m:g}"
        return "-"
    print(f"{os.path.basename(st)} {b}: moves {own:.1f} by itself, answer above {level:.1f}", flush=True)
    if "--grid" in a:
        print("       x:", *(f"{q:>5}" for q in range(16, 320, 48)))
        for q in range(20, 240, 40):
            print(f"y {q:>4}:   ", *(f"{trial(0, 6 * m, p, q):>5}" for p in range(16, 320, 48)), flush=True)
        lens = []
    for n in lens:
        print(f"{n * 1000 / 60 / m:4.0f} ms:", " ".join(f"{trial(p, n):>5}" for p in phases), flush=True)
    os.remove(ready + ("" if os.path.exists(ready) else ".xz"))


if __name__ == "__main__":
    main()
