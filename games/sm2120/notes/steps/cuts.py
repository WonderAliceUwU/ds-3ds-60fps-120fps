"""OpenGL: changes of shot. Two big changes of picture in a row with the codes where the original has one = a picture halfway between two shots.
python cuts.py state...     Each dialogue is passed with A. A dialogue goes at the original's speed, so the times are the same."""
from glsame import *
if __name__ == "__main__":
    seq = script(os.environ.get("SCRIPT", "_*30 A*5 " * 34))
    for st in sys.argv[1:]:
        r = []
        for codes in (0, 1):
            q = run(st, codes, False, seq)[0]; s = np.array([small(p) for p in q["p"][:, :192]]).astype("f4")
            d = (np.abs(np.diff(s, axis=0)).max(-1) > 24).mean((1, 2)) * 100; r.append([(i, round(float(q["t"][i + 1]), 2), round(float(d[i]))) for i in range(5, len(d)) if d[i] > 20])
        pair = lambda x: [b[1:] for a, b in zip(x, x[1:]) if b[0] == a[0] + 1]
        print(st, "| big changes: original", len(r[0]), "codes", len(r[1]), "| in a row:", pair(r[0]), pair(r[1]), flush=True)
