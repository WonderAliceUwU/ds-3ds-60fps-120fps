"""Is every new picture halfway between its neighbours?   mid.py <state> "<keys>"
Per patched VBlank: triangles drawn, and for the in-between pictures the vertex distance to the true
midpoint of the pictures before and after, relative to the distance those two moved (0 = perfect, 1 = no better than a copy)."""
from um import *
import numpy as np
def rows(st, keys, patch=True, defs=()):
    e = bootp(st, defs, patch); e.triangles(); o = []
    play(e, keys, lambda e: o.append(e.triangles()))
    return e, o
if __name__ == "__main__":
    e, o = rows(sys.argv[1], sys.argv[2])
    pics = [t for t in o if len(t)]
    print("VBlanks", len(o), "with a picture", len(pics), stats(e))
    out = []
    for k in range(3, len(pics) - 1):
        a, b, c = pics[k - 1], pics[k], pics[k + 1]
        if not (len(a) == len(b) == len(c)): out.append((k, "shape", len(a), len(b), len(c))); continue
        a, b, c = (np.clip(np.nan_to_num(x[..., :2]), -2, 2) for x in (a, b, c))
        mv = np.abs(c - a).mean(); err = np.abs(b - (a + c) / 2).mean()
        out.append((k, "%.5f" % mv, "%.2f" % (err / mv) if mv > 1e-7 else "still"))
    for r in out[:int(sys.argv[3]) if len(sys.argv) > 3 else 40]: print(*r)
