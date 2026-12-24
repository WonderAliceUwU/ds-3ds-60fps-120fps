"""Compare two survey folders (original, 120): same commands in the same order, and at the same time?

    python games3ds/aa5/notes/compare.py out/aa5/sv60 out/aa5/sv120 [--detail N]

The bot presses A relative to the last command, so a constant offset (loading) means nothing: the numbers are the
time between consecutive commands, 120 minus original, in VBlanks (1/60 s). `drift` is the total over the scene.
"""
import glob
import os
import sys


def load(f):
    rows, end = [], ""
    for l in open(f):
        if l.startswith("end"):
            end = l.split()
        else:
            rows.append(tuple(map(int, l.split())))
    return rows, end


if __name__ == "__main__":
    A, B = sys.argv[1:3]
    det = sys.argv[4] if len(sys.argv) > 4 else None
    tot = same = 0
    for f in sorted(glob.glob(A + "/*.txt")):
        n = os.path.basename(f)
        if not os.path.exists(f"{B}/{n}") or (det and not n.startswith(det)):
            continue
        (a, ea), (b, eb) = load(f), load(f"{B}/{n}")
        k = 0
        while k < min(len(a), len(b)) and a[k][2:] == b[k][2:]:
            k += 1
        d = [(b[i][0] - b[i - 1][0]) - (a[i][0] - a[i - 1][0]) for i in range(1, k)]
        off = [(abs(x), i + 1, x) for i, x in enumerate(d) if abs(x) > 4]
        full = k >= min(len(a), len(b))
        ok = full and not off
        tot += 1
        same += ok
        ua, ub = (int(e[3]) / int(e[1]) * 60 for e in (ea, eb))
        if det or not ok:
            print(n[:-4], f"events {len(a)}/{len(b)} equal {k}", f"upd/s {ua:.1f}/{ub:.1f}", "drift", sum(d),
                  "off:", " ".join(f"#{i} E{a[i - 1][2]:03d}>E{a[i][2]:03d} {a[i][0] - a[i - 1][0]}{x:+d}" for _, i, x in sorted(off, reverse=True)[:5]))
            if not full:
                print("   then", [(r[2], r[3]) for r in a[k:k + 3]], "against", [(r[2], r[3]) for r in b[k:k + 3]])
    print("scenes", tot, "equal", same)
