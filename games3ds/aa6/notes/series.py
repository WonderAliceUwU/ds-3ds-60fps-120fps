"""Values over time, the same state continued at 30 and at 120 (after speeds.py names a suspect, or for one class).

    python games3ds/aa6/notes/series.py STATE ADDR[:f|I|B],CLASS+OFF[:t],.. [VB=120] [EVERY=4] ["SETUP: wN, KEY, Tx,y"]

CLASS+OFF: the first two objects of that class that are in the heap after the setup."""
import json
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import numpy as np
from rates import addr, snap


def find(g, cls, x=[]):
    vt = json.load(open("out/aa6/classes.json"))[cls][1]
    if not x:
        x.append(snap(g))
    return [addr(int(i)) for v in (vt, vt - 4) for i in np.flatnonzero(x[0] == v) if addr(int(i)) >= 0x08000000][:2]


def one(st, fps, W, vb, every, setup):
    from aa6 import AA6
    g = AA6(f"series{fps}_{os.getpid()}", fps=fps)
    g.load(st, fps)
    for a in setup.split():
        if a[0] == "w":
            g.go(int(a[1:]))
        else:
            g.touch = tuple(map(int, a[1:].split(","))) if a[0] == "T" else None
            g.go(5, None if g.touch else a)
            g.touch = None
    A = []
    for w in W:
        w, t = (w + ":f").split(":")[:2]
        if "+" in w:
            c, o = w.split("+")
            A += [(w, a + int(o, 16), t) for a in find(g, c)]
        else:
            A.append((w, int(w, 16), t))
    out = [[] for _ in A]
    for v in range(0, vb, every):
        for (w, a, t), o in zip(A, out):
            o.append(f"{g.read(a, {'f': 'f32', 'I': 'u32', 'B': 'u8'}[t]):.4g}")
        g.go(every)
    print("\n".join(f"{w}@{a:x} {fps:3}: {' '.join(o)}" for (w, a, t), o in zip(A, out)), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:] + ["120", "4", "w10"][len(sys.argv) - 3:]
    for f in (30, 120):
        if not os.fork():
            one(a[0], f, a[1].split(","), int(a[2]), int(a[3]), a[4])
            os._exit(0)
    while True:
        try:
            os.wait()
        except ChildProcessError:
            break
