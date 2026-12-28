"""How far are the game's own pictures with the patch from the original's?   pixdiff.py <state> "<keys>" [step]
Per picture: triangles that differ, and the largest and mean distance in pixels of the 400-wide screen."""
from um import *
import numpy as np, pickle, subprocess, tempfile
def rec(st, keys, patch, path):
    e = bootp(st, patch=patch); e.triangles(); o = []; c = [0]
    def each(e):
        t = e.triangles(); n = stats(e)["count"] if patch else 0
        if len(t) and n == c[0]: o.append((e.frame, t))
        c[0] = n
    play(e, keys, each); pickle.dump(o, open(path, "wb"))
if __name__ == "__main__":
    if sys.argv[1] == "rec": rec(sys.argv[2], sys.argv[3], sys.argv[4] == "1", sys.argv[5]); sys.exit()
    d = tempfile.mkdtemp(dir=OUT + "tmp")
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "rec", *sys.argv[1:3], p, d + "/" + p]) for p in "01"]; [p.wait() for p in ps]
    a, b = (pickle.load(open(d + "/" + p, "rb")) for p in "01"); print(len(a), len(b))
    for k in range(0, min(len(a), len(b)), int(sys.argv[3]) if len(sys.argv) > 3 else 8):
        (f, x), (g, y) = a[k], b[k]
        if len(x) != len(y): print(k, f, g, "shape", len(x), len(y)); continue
        ok = (np.abs(np.nan_to_num(x[..., :2], nan=9)) < 1.3).all((1, 2)); v = np.abs(x - y)[..., :2].max((1, 2)) * 200
        uv = np.abs(np.nan_to_num(x - y))[..., 2:].max((1, 2)); w = np.nonzero(v > 0)[0]; v = v[ok]
        print(k, f, g, "tris", len(x), "moved", int((v > 0).sum()), "max %.3f px mean %.4f px" % (np.nanmax(v), np.nanmean(v)), "uv", int((uv > 0).sum()), "index", (int(w[0]), int(w[-1])) if len(w) else "")
