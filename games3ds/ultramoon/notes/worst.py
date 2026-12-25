"""Scan a long stretch with the patch and list the pictures that are not halfway.   worst.py <state> "<keys>" [defs]
Also prints the share of VBlanks with a new picture and the cut statistics."""
from mid import *
if __name__ == "__main__":
    e = bootp(sys.argv[1], sys.argv[3:]); e.triangles(); o = []; made = []; c = [0]
    def each(e):
        o.append(e.triangles()); n = stats(e); made.append(n["count"] != c[0]); c[0] = n["count"]
    play(e, sys.argv[2], each)
    idx = [i for i, t in enumerate(o) if len(t)]; pics = [o[i] for i in idx]
    r = [x for x in judge(pics) if made[idx[x[0]]]]
    sh = [x for x in r if len(x) == 2]; ok = [x for x in r if len(x) > 2]
    bad = [x for x in ok if x[3] > 10]
    print("VBlanks", len(o), "pictures", len(idx), "made", len(r), "| shape differs", len(sh), "| >10% off the midpoint", len(bad), stats(e))
    print("held VBlanks at", [i for i in range(len(o)) if not len(o[i])][:40])
    for x in bad[:25]: print("  vb", idx[x[0]], "%.4f moved err %.2f off %.0f%%" % x[1:])
