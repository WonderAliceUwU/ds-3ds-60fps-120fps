"""The one test: original against patch, same state, same keys.   check.py <state> "<keys>" [-v]
 same   the game's own pictures with the patch are the original's, triangle by triangle, at the same VBlank
 made   the pictures in between; "off" = more than 10 % of the moving triangles not halfway (camera cuts are listed apart)
 CONTROL=1 in the environment: original against original (loadings are not repeatable on the bench)
 held   VBlanks without any new picture, and those with one in the original (30 a second at best)"""
from mid import *
import hashlib, pickle, subprocess, tempfile
def record(state, keys, patch, path):
    e = bootp(state, patch=patch) if state != "-" else boot()
    e.triangles(); o = []; made = []; cut = []; c = [0, 0]
    def each(e):
        o.append(e.triangles()); n = stats(e) if patch else {"count": 0, "cuts": 0}
        made.append(n["count"] - c[0]); cut.append(n["cuts"] - c[1]); c[:] = n["count"], n["cuts"]
    play(e, keys, each)
    h = [hashlib.md5(t.tobytes()).hexdigest() if len(t) else "" for t in o]
    res = dict(h=h, made=made, cut=cut, n=[len(t) for t in o])
    res["judge"] = []; res["stats"] = {}
    if patch:
        idx = [i for i, t in enumerate(o) if len(t)]
        res["judge"] = [(idx[x[0]],) + tuple(x[1:]) for x in judge([o[i] for i in idx]) if made[idx[x[0]]]]
        res["stats"] = stats(e)
    pickle.dump(res, open(path, "wb"))
if __name__ == "__main__":
    if sys.argv[1] == "rec": record(sys.argv[2], sys.argv[3], sys.argv[4] == "1", sys.argv[5]); sys.exit()
    d = tempfile.mkdtemp(dir=OUT + "tmp")
    ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "rec", sys.argv[1], sys.argv[2], "0" if os.environ.get("CONTROL") else p, d + "/" + p]) for p in "01"]
    if any([p.wait() for p in ps]): sys.exit("failed")
    a, b = (pickle.load(open(d + "/" + p, "rb")) for p in "01")
    n = len(a["h"]); own = [i for i in range(n) if a["h"][i]]
    diff = [i for i in own if a["h"][i] != b["h"][i]]
    extra = [i for i in range(n) if b["h"][i] and not a["h"][i] and not b["made"][i]]
    import difflib                      # same pictures in the same order, wherever a loading moved the phase by a VBlank
    sa, sb = [a["h"][i] for i in own], [b["h"][i] for i in range(n) if b["h"][i] and not b["made"][i]]
    order = sum(m.size for m in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_matching_blocks())
    late = max([0] + [y - x for x, y in zip([i for i in own], [i for i in range(n) if b["h"][i] and not b["made"][i]])])
    j = b["judge"]; sh = [x for x in j if len(x) == 2]; ok = [x for x in j if len(x) > 2]
    bad = [x for x in ok if x[3] > 10 and not b["cut"][x[0]]]
    print(f'{sys.argv[1]:8s} VBlanks {n}  pictures {len(own)} -> {sum(1 for h in b["h"] if h)}  same {order}/{len(own)} (at the same VBlank {len(own)-len(diff)}, latest by {late})'
          f'  halfway {len(ok)-len(bad)}/{len(ok)}  shape {len(sh)}  cuts {sum(b["cut"])}  held {b["h"].count("")} (orig {a["h"].count("")})  extra {len(extra)}')
    if "-v" in sys.argv:
        print(" first different", diff[:10], " held", [i for i in range(n) if not b["h"][i]][:30], b["stats"])
        for x in bad[:30]: print("  vb %d  %.4f moved  err %.2f  off %.0f%%" % x)
