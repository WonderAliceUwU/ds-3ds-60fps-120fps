"""Is every new picture halfway between its neighbours?   mid.py <state> "<keys>" [print every N]"""
from um import *
import numpy as np
def rows(st, keys, patch=True, defs=()):
    e = bootp(st, defs, patch); e.triangles(); o = []
    play(e, keys, lambda e: o.append(e.triangles()))
    return e, o
def judge(pics, lo=3):
    """-> [(k, mean move of on-screen triangles, median err/move, % of moving triangles not near the midpoint) | (k, 'shape')]
    err 0 = exactly halfway, 0.5 = a copy of a neighbour."""
    out = []
    for k in range(lo, len(pics) - 1):
        a, b, c = pics[k - 1:k + 2]
        if not (len(a) == len(b) == len(c)): out.append((k, "shape")); continue
        ok = np.ones(len(a), bool)
        for x in (a, b, c): ok &= (np.abs(np.nan_to_num(x[..., :2], nan=9)) < 1.3).all((1, 2))
        a, b, c = a[ok][..., :2], b[ok][..., :2], c[ok][..., :2]
        mv = np.abs(c - a).max((1, 2)); err = np.abs(b - (a + c) / 2).max((1, 2))
        m = mv > 0.002                      # 0.4 pixels of the top screen
        if m.sum() < 20: m[:] = False       # a few triangles at the clipping border are not a movement
        out.append((k, float(mv.mean()) if len(mv) else 0., float(np.median(err[m] / mv[m])) if m.any() else 0.,
                    100. * float((err[m] > 0.3 * mv[m]).mean()) if m.any() else 0.))
    return out
if __name__ == "__main__":
    e, o = rows(sys.argv[1], sys.argv[2], defs=sys.argv[4:])
    pics = [t for t in o if len(t)]; r = judge(pics)
    print("VBlanks", len(o), "pictures", len(pics), stats(e))
    for x in r[::int(sys.argv[3]) if len(sys.argv) > 3 else 4]:
        print(x[0], "%.4f moved  err %.2f  off %.0f%%" % x[1:] if len(x) > 2 else x[1])
