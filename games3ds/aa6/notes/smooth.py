"""What does not move at 120, and the delay of a press, place by place. Pictures, not counters.

    python games3ds/aa6/notes/smooth.py [PLACE ...]

Original: 60 pictures a second (each update is seen twice). Patch: 120 pictures a second. The same stretch of time from the same
state. Per 8x8 tile, changes a second in both; "stuck" = changes at the 30 of the original and at 45 or fewer in the patch, so
there is something to draw in between and it is not drawn. Delay: first picture that differs from the same run without the press.
"""
import subprocess
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import numpy as np

N, D = 24, 14  # VBlanks of 1/60 s: motion, and the control run without the press
K = "out/aa6/k/"
E = "out/aa6/enter_"  # states of enter.py
PLACES = {  # state, what is pressed: key, "Tx,y", "+x,y" circle pad; "!" = held all along
    "examine": ("out/aa6/exa_30.st", "!+1,0.4"),
    "point_movie": (K + "movie.st", "!+1,0"),
    "spirit": (K + "spirit.st", "RIGHT"),
    "spirit_text": (K + "spirit2.st", "A"),
    "cross_exam": (K + "exam3d.st", "RIGHT"),
    "testimony": (K + "testi.st", "A"),
    "mood_matrix": (K + "matrix.st", "RIGHT"),
    "mood_start": (K + "kokoro.st", ""),
    "evidence": (K + "penalty.st", "RIGHT"),
    "puzzle_box": (K + "puzzle.st", "!RIGHT"),
    "fingerprints": (K + "dust.st", "!+0.5,0"),
    "invest_menu": (K + "inv1.st", "DOWN"),
    "wall": (K + "wall.st", ""),
    "topview": (K + "topview.st", ""),
    "insight_list": (K + "assertion.st", "DOWN"),
    "staff": (K + "staff.st", ""),
    "perceive": (E + "mnk1.st", "!+1,0.4"),
    "perceive_touch": (E + "mnk1.st", "T100,150"),
    "perceive_miss": (E + "mnk1.st", "A"),
}


def film(name, st, fps, press, n):
    from aa6 import AA6
    g = AA6(f"smooth_{name}_{fps}", fps=fps)
    out = []

    def keep():
        d, w, h, p = g.fb
        out.append(np.frombuffer(bytes(d), np.uint8).reshape(h, p)[:, :w * (4 if g.pixfmt == 1 else 2)].copy())
    r = []
    for keys in (press, "") if press else ("",):
        g.each = None
        g.load(st, fps)
        g.go(20)
        g.draw(True)
        g.go(3)
        out, g.each = [], keep
        held, a = keys[:1] == "!", keys.lstrip("!")
        for i in range(n):
            on = a and (held or i < 5)
            g.touch = tuple(map(int, a[1:].split(","))) if on and a[0] == "T" else None
            g.stick = tuple(map(float, a[1:].split(","))) if on and a[0] == "+" else None
            g.step(a if on and a[0] not in "T+" else None)
        r.append(np.stack(out))
    np.savez(f"out/aa6/smooth_{name}_{fps}.npz", *r)


def tiles(F):
    c = F[1:] != F[:-1]
    b = c.shape[2] // 400
    return c[:, :480, :400 * b].reshape(len(c), 60, 8, 50, 8 * b).any((2, 4))


def delay(r, ms):
    if len(r) < 2:
        return "-"
    d = np.flatnonzero((r[0] != r[1]).any((1, 2)))
    return f"{(d[0] + 1) * ms:.0f}" if len(d) else "none"


if __name__ == "__main__":
    if sys.argv[1:2] == ["-one"]:
        film(sys.argv[2], PLACES[sys.argv[2]][0], int(sys.argv[3]), PLACES[sys.argv[2]][1], N)
        sys.exit()
    print("place            part    moving tiles: changes a second original / patch   stuck   delay ms original / patch")
    for name in sys.argv[1:] or PLACES:
        for p in [subprocess.Popen([sys.executable, __file__, "-one", name, f]) for f in ("30", "120")]:
            p.wait()
        A, B = ([z[k] for k in z.files] for z in (np.load(f"out/aa6/smooth_{name}_{f}.npz") for f in (30, 120)))
        d = delay(A, 1000 / 60) + " / " + delay(B, 1000 / 120)
        ca, cb = tiles(A[0]), tiles(B[0])
        fa, fb = 60 * ca.mean(0), 120 * cb.mean(0)
        for part, s in (("top", slice(0, 30)), ("bottom", slice(30, 60))):
            m = fa[s] >= 20
            rate = f"{fa[s][m].mean():.0f} / {fb[s][m].mean():.0f}" if m.any() else "nothing moves"
            print(f"{name:16} {part:7} {rate:20} {(m & (fb[s] <= 45)).sum():4} of {m.sum():<5} {d}", flush=True)
            d = ""
