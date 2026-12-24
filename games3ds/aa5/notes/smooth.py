"""What still changes at 60 or less, and the delay of a press, place by place. Pictures, not counters.

    python games3ds/aa5/notes/smooth.py [PLACE ...]

The bench draws 60 pictures a second, so the patch runs at half speed (mFps 15, mMaxFps 60: the step of 120, 1/4) and every
picture is one of the 120. Original: N pictures. Patch: 2N pictures of the same stretch of game time. Per 8x8 tile:
changes in both; "stuck" = changes in 3 of 4 pictures of the original but in 6 of 10 or fewer of the patch, so it has
something to draw in between and does not. Delay: first picture that differs from the same run without the press, in ms.
"""
import sys

sys.path.insert(0, "games3ds/aa5/notes")
import numpy as np
from aa5 import AA5, SMAIN

N, D = 12, 7  # pictures of the original: motion, and the control run without the press
PLACES = {  # state, setup (as in dual.py), what is pressed: key, "Tx,y", "+x,y" circle pad; "!" = held all along
    "title": ("orig_b", "w30", "A"),
    "dialogue3d": ("orig_h", "w8", ""),
    "next_line": ("orig_h", "w220", "A"),
    "next_line_touch": ("orig_h", "w220", "T160,120"),
    "testimony": ("ce", "w150", "A"),
    "press": ("ce", "w150", "L"),
    "objection": ("ceo_60", "w10 T160,16 w40", ""),
    "evidence_open": ("ce", "w150", "T265,15"),
    "mood": ("k3", "w60", ""),
    "review": ("rv", "w220", "A"),
    "locks": ("tl", "w200", ""),
    "menu": ("x2", "w100", "RIGHT"),
    "menu_open": ("x2", "w100", "A"),
    "cursor": ("xe0_60", "w10", "!+1,0.4"),
    "camera": ("xe0_60", "w10", "RIGHT"),
    "backlog": ("rv_60", "w100 T134,222 w80", "!UP"),
    "save": ("cr2_60", "w10", "B"),
    "verdict": ("go2_60", "w5 A w45", ""),
    "extras": ("ex0_60", "w20", "RIGHT"),
}


def act(g, a, n, f=None):
    for i in range(n):
        g.touch = tuple(map(int, a[1:].split(","))) if a[:1] == "T" else None
        g.stick = tuple(map(float, a[1:].split(","))) if a[:1] == "+" else None
        g.step(None if a[:1] in ("T", "+", "") else a)
        if f:
            f(i)
    g.touch = g.stick = None


def film(g, st, base, press, n):
    held = press[:1] == "!"
    press = press.lstrip("!")
    g.load_state(st)
    g.run(1)
    if base == 15:
        g.load_patch()
        g.write(g.read(SMAIN) + 0x2C, 15.0)
    g.draw(True)
    g.run(3)
    out = []

    def keep(_):
        d, w, h, p = g.fb
        out.append(np.frombuffer(bytes(d), np.uint8).reshape(h, p)[:, :w * (4 if g.pixfmt == 1 else 2)].copy())
    keep(0)
    k = n if held else min(n, 5 * 30 // base)
    act(g, press, k, keep)
    act(g, "", n - k, keep)
    g.draw(False)
    return np.stack(out)


def tiles(F):
    c = (F[1:] != F[:-1])
    b = c.shape[2] // 400
    c = c[:, :480, :400 * b].reshape(len(c), 60, 8, 50, 8 * b).any((2, 4))
    return c


def delay(a, b, ms):
    d = np.flatnonzero((a[:len(b)] != b).any((1, 2)))
    return f"{d[0] * ms:.0f}" if len(d) else "-"


if __name__ == "__main__":
    print("place            part    moving tiles: changes a second original / patch   stuck at 60   delay ms original / patch")
    for name in sys.argv[1:] or PLACES:
        st, setup, press = PLACES[name]
        g = AA5(f"smooth_{name}")
        g.load(f"out/aa5/{st}.st", 60.0)
        for a in setup.split():
            act(g, "", int(a[1:])) if a[0] == "w" else act(g, a, 5)
        s = f"{g.dir}/s.st"
        g.save_state(s)
        A, B = film(g, s, 30, press, N), film(g, s, 15, press, 2 * N)
        d = ""
        if press:
            d = delay(A, film(g, s, 30, "", D), 1000 / 60) + " / " + delay(B, film(g, s, 15, "", 2 * D), 1000 / 120)
        ca, cb = tiles(A), tiles(B)
        fa, fb = ca.mean(0), cb.mean(0)
        stuck = (fa >= .75) & (fb <= .6)
        for part, r in (("top", slice(0, 30)), ("bottom", slice(30, 60))):
            m = (ca[:, r].sum(0) >= 3)
            rate = f"{60 * fa[r][m].mean():.0f} / {120 * fb[r][m].mean():.0f}" if m.any() else "nothing moves"
            y, x = np.nonzero(stuck[r])
            box = f"{len(x)} of {m.sum()}, x {x.min() * 8}-{x.max() * 8 + 8} y {y.min() * 8}-{y.max() * 8 + 8}" if len(x) else f"0 of {m.sum()}"
            print(f"{name:16} {part:7} {rate:20} {box:40} {d}", flush=True)
            d = ""
        np.savez_compressed(f"{g.dir}/film.npz", A=A, B=B)
