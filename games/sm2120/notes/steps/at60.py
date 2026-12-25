"""at60.py state... : what is left at 60. Squares of 8x8 px that change nearly always in one half of the step and nearly never in the other.
Standing still for a second, then running. One row per place in out/sm2120/at60.png: the picture, and the picture with those squares lit."""
from lib import *
rows = []
for st in sys.argv[1:]:
    line = []
    for name, held in (("still", ""), ("run", "RIGHT")):
        m = machine(st, True); m.f(wm.keys(held) if held else 0, n=60); p = []
        for i in range(120):
            m.f(wm.keys(held) if held else 0); p.append(np.concatenate([np.asarray(rgb(s)).reshape(192, 256, 3) for s in m.screens()]).copy())
        d = np.array([(a != b).any(-1).reshape(48, 8, 32, 8).any((1, 3)) for a, b in zip(p, p[1:])])
        e, o = d[::2].mean(0), d[1::2].mean(0)
        lit = (np.maximum(e, o) > .15) & (np.minimum(e, o) < .25 * np.maximum(e, o))
        both = (np.minimum(e, o) > .15)
        line.append(f"{name}: at 60 {lit[:24].sum()} up {lit[24:].sum()} down, at 120 {both[:24].sum()} up {both[24:].sum()} down")
        q = p[-1].copy(); mask = np.kron(lit, np.ones((8, 8), bool)); q[~mask] //= 3
        rows += [p[-1], q]
    print(st, *line, sep=" | ", flush=True)
from PIL import Image
n = 8; h = [np.concatenate(rows[i:i + n] + [np.zeros_like(rows[0])] * (n - len(rows[i:i + n])), 1) for i in range(0, len(rows), n)]
Image.fromarray(np.concatenate(h).astype("u1")).save(ROOT + "/out/sm2120/at60.png")
