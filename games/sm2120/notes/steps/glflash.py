"""OpenGL: pictures unlike both neighbours while these are alike (a thing shown or missing for one refresh), and how far every picture of the
original is from the nearest one with the codes: python glflash.py state...     ARM9=2 for the processor at x2. GLHOST as in glsame.py.
Squares of 8 x 8; 'flash' is a square further than 24 of 255 from both neighbours, that are within 8 of each other. Of a sheet KEEP=1
keeps the first ones. At 120 Hz the codes have twice the pictures, and a blink of one step of the original lasts two."""
from glsame import *


def flashes(q):
    s = np.array([small(p) for p in q["p"][:, :192]]).astype("f4")
    a, b, c = s[:-2], s[1:-1], s[2:]
    odd = (np.abs(b - a).max(-1) > 24) & (np.abs(b - c).max(-1) > 24) & (np.abs(a - c).max(-1) < 8)
    n = odd.sum((1, 2)); return s, n


if __name__ == "__main__":
    seq = script(os.environ.get("SCRIPT", P0))
    for st in sys.argv[1:]:
        r = []
        for codes in (False, True):
            q, e = run(st, codes, False, seq, os.environ.get("ARM9") if codes else None); s, n = flashes(q); at = np.nonzero(n > 0)[0] + 1
            new = sum((x != y).any() for x, y in zip(q["p"][:-1, :192], q["p"][1:, :192])) / (q["t"][-1] - q["t"][0])
            r.append((q, s, n, at, e, new))
        (qo, so, no, ao, _, wo), (qc, sc, nc, ac, e, wc) = r
        near = [min((np.abs(sc[j] - so[i]).max(-1) > 12).mean() * 100 for j in range(max(0, 2 * i - 10), min(len(sc), 2 * i + 11))) for i in range(10, len(so) - 6, 4)]
        print(f"{st} new pictures {wo:.0f} {wc:.0f} | pictures with a flash {len(ao)} of {len(so)}, {len(ac)} of {len(sc)}; squares, worst {no.max()} {nc.max()} at {ac[:8].tolist()} "
              f"| original to the nearest: {np.median(near):.2f} % of squares, 95 % {np.percentile(near, 95):.2f}, GL errors {e}", flush=True)
        if os.environ.get("KEEP") and len(ac):
            w = sorted(ac, key=lambda i: -nc[i - 1])[:3]; sheet([qc["p"][k].reshape(2, 192, 256) for i in w for k in (i - 1, i, i + 1)], f"{ROOT}/out/sm2120/glflash_{st}.png", 3)
