"""Where the game's own pictures differ between two runs.   dif.py <state> "<keys>" [patch]   (without "patch": original against itself with one frame's CPU stolen)"""
from mid import *
import pickle, subprocess
if sys.argv[1] == "rec":
    e, o = rows(sys.argv[2], sys.argv[3], sys.argv[4] == "1"); pickle.dump(o, open(sys.argv[5], "wb")); sys.exit()
f = [OUT + f"tmp/dif{p}" for p in "01"]
ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "rec", sys.argv[1], sys.argv[2], p, f[int(p)]]) for p in "01"]
[p.wait() for p in ps]; a, b = (pickle.load(open(x, "rb")) for x in f); k = 0
for i, (x, y) in enumerate(zip(a, b)):
    if len(x) and x.tobytes() != y.tobytes():
        if len(x) != len(y): print(i, "count", len(x), len(y))
        else:
            d = np.abs(np.nan_to_num(x - y)).max((1, 2)); w = np.flatnonzero(d > 0)
            print(i, "of", len(x), "differ", len(w), "tri", w[0], "..", w[-1], "max %.5f" % d.max(), "median %.6f" % np.median(d[w]), "xy %.5f" % np.abs(np.nan_to_num(x - y))[..., :2].max())
        k += 1
        if k > 11: break
