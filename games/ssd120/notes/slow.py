"""What still changes 60 times a second or less with the codes, layer by layer: random play, and for everything drawn the
share of its movement that falls in one single quarter of the step (100% = it still goes at 30; 25% = smooth).

    python games/ssd120/notes/slow.py a1,b1 8          states, seconds

poly = 3D polygons by texture (movement in pixels); obj = sprites by entry; bg = scroll of a layer; pal, vram = changes a second."""
import multiprocessing as mp
import sys
from collections import defaultdict

import numpy as np

from play_stats import ROOT, play
from wm import M, words  # noqa: F401

G = 0x01FFCBBC - 0x01FF8000


def one(a):
    s, secs = a
    m = M("ssd120", refresh=2, arm9=4, state=ROOT + f"/out/ssd120/st/{s}.mln", codes=ROOT + "/games/ssd120/codes.txt")
    m.f(0, n=40)
    k = play(3, int(secs * 60))
    move, times = defaultdict(lambda: np.zeros(4)), defaultdict(int)
    old = None
    for i in range(len(k) * 2):
        m.f(k[i // 2])
        g = int(m.itcm[G]) & 3
        p, oam, pal, bg = m.polygons(), m.oam.copy(), m.pal.copy(), m.layers().copy()
        v = [hash(m.vram(b).tobytes()) for b in range(9)]
        if old:
            op, oo, opal, obg, ov = old
            for key in set(p[:, 0]) & set(op[:, 0]):
                x, y = p[p[:, 0] == key], op[op[:, 0] == key]
                if len(x) == len(y):
                    d = np.abs(x[:, 3:] - y[:, 3:]).sum(1)
                    if d.max() < 40:
                        move["poly %x" % int(key)][g] += d.mean()
            for e, n in ((0, "upper"), (1, "lower")):
                w, u = (z[e * 1024:e * 1024 + 1024].view("<u2").reshape(-1, 4) for z in (oam, oo))
                on = ((w[:, 0] >> 8 & 3) != 2) & ((u[:, 0] >> 8 & 3) != 2) & (w[:, 2] == u[:, 2])
                dx = np.abs((w[:, 1] & 511).astype(int) - (u[:, 1] & 511))
                dy = np.abs((w[:, 0] & 255).astype(int) - (u[:, 0] & 255))
                for j in np.nonzero(on & (dx + dy > 0) & (dx + dy < 40))[0]:
                    move[f"obj {n}"][g] += dx[j] + dy[j]
                times[f"obj {n} picture"] += bool((w[:, 2] != u[:, 2]).any())
                times[f"pal {n}"] += bool((pal[e * 1024:e * 1024 + 1024] != opal[e * 1024:e * 1024 + 1024]).any())
                for j in range(1, 17):
                    if bg[e, j] != obg[e, j]:
                        move[f"bg {n} {j}"][g] += min(abs(int(bg[e, j]) - int(obg[e, j])), 999)
            for b in range(9):
                times["vram " + "ABCDEFGHI"[b]] += v[b] != ov[b]
        old = p, oam, pal, bg, v
    rows = [f"{s}:"]
    for n, w in sorted(move.items(), key=lambda q: -q[1].sum()):
        if w.sum() > 8 and w.max() / w.sum() > .5:
            rows.append(f"   {n:20s} {w.max() / w.sum() * 100:3.0f}% in one quarter, {w.sum() / secs:6.1f} a second")
    smooth = sum(w.sum() > 8 and w.max() / w.sum() <= .5 for w in move.values())
    rows.append(f"   smooth: {smooth};  changes/s: " + ", ".join(f"{n} {c / secs:.0f}" for n, c in times.items() if c > 2 * secs))
    return "\n".join(rows)


if __name__ == "__main__":
    jobs = [(s, float(sys.argv[2])) for s in sys.argv[1].split(",")]
    with mp.get_context("spawn").Pool(2) as pool:
        for r in pool.imap(one, jobs):
            print(r, flush=True)
