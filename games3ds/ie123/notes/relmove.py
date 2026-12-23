"""Does anything on the final pictures move and come back? A picture counts as new when only the camera moved, and a matrix
log misses what is calculated later: this looks at what is shown. Every 16x16 block is followed from one picture to the next
(below a pixel). swing: it moves one way and then the other by 0.7 pixels or more, twice in a row (a double image).
uneven: its steps go long, short, long, short by 0.7 pixels or more around the mean, three in a row (60 Hz motion under a 120 Hz
camera, or a swing). moving: blocks that moved at all, so 0 of 0 is not taken for a pass.

    IE_HZ120=1 IE_INTERP120=1 relmove.py <state> <n60> "<script>" [--game 2] [--save DIR] [--top | --bottom] [--mult 2] [--from N]
        [--cpu PCT] [--orig site:word,...] [--out pictures.npz] [--where] [--nopatch]
--orig puts sites back (before/after of one hook); the 60 Hz run (--mult 1) of the same scene is the reference."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
B, R = 16, 8


def grab(st, n, script, game, orig, patch=True):
    from even120 import G, words
    from hz120 import steps
    from ie import make_emu
    e = make_emu(st)
    for a, v in (words(game) if patch else {}).items():
        if e.host(a):
            e.write(a, v, 4)
    for x in filter(None, orig.split(",")):
        e.write(*(int(y, 16) for y in x.split(":")), 4)
    m, seq, ran, pics, deltas = int(os.environ["EMU3DS_VBLANK_MULT"]), steps(script), 0, [], []
    for f in range(n * m):
        keys, e.touch = seq[min(max(ran - (m > 1), 0), len(seq) - 1)]
        e.step(keys)
        d = min(e.read(G[game]["delta"]), 8) if e.host(G[game]["delta"]) else 1
        ran += d if patch else 1
        deltas.append(d)
        data, w, h, p = e.fb
        pics.append(np.frombuffer(data, np.uint8).reshape(h, p)[:, :w * 4].reshape(h, w, 4)[:, :, 2::-1].copy())
    return np.stack(pics), np.array(deltas)


def flow(p, q):
    """Per block of p: (dx, dy, error, contrast) of its best place in q."""
    h, w = (s // B * B for s in p.shape)
    pad = np.pad(q, R, constant_values=1e4)
    cost = np.empty((2 * R + 1, 2 * R + 1, h // B, w // B), np.float32)
    for i in range(2 * R + 1):
        for j in range(2 * R + 1):
            d = (pad[i:i + h, j:j + w] - p[:h, :w]) ** 2
            cost[i, j] = d.reshape(h // B, B, w // B, B).mean((1, 3))
    c = cost.reshape(-1, h // B, w // B)
    k = c.argmin(0)
    i, j = np.divmod(k, 2 * R + 1)
    y, x = np.indices(k.shape)

    def sub(axis, at):
        lo, hi = np.clip(at - 1, 0, 2 * R), np.clip(at + 1, 0, 2 * R)
        a, b, g = ((cost[t, j, y, x] if axis == 0 else cost[i, t, y, x]) for t in (lo, at, hi))
        den = a - 2 * b + g
        ok = (at > 0) & (at < 2 * R) & (den > 1e-3) & (np.maximum(a, g) < 1e6)
        return np.where(ok, 0.5 * (a - g) / np.where(ok, den, 1), 0)
    cell = p[:h, :w].reshape(h // B, B, w // B, B)
    return np.stack([j - R + sub(1, j), i - R + sub(0, i), np.sqrt(c.min(0)), cell.std((1, 3))])


def swings(pics):
    """-> per picture and block: size of its swing, of its unevenness (0 = none), whether it moved"""
    g = pics.astype(np.float32).mean(3)
    f = np.stack([flow(a, b) for a, b in zip(g, g[1:])])                 # picture, (dx, dy, err, contrast), y, x
    good = (f[:, 2] < 0.6 * f[:, 3]) & (f[:, 3] > 6) & (np.abs(f[:, :2]).max(1) < R)
    out = np.zeros((len(f), *good.shape[1:]))
    une = np.zeros_like(out)
    for a in (0, 1):
        d = f[:, a]
        turn = (d[:-1] * d[1:] < 0) & (np.minimum(abs(d[:-1]), abs(d[1:])) >= 0.7) & good[:-1] & good[1:]
        both = turn[:-1] & turn[1:]                                       # there, back and there again
        out[1:-1] = np.maximum(out[1:-1], np.where(both, np.minimum(abs(d[1:-1]), abs(d[2:])), 0))
        z = d[1:-1] - (d[:-2] + d[2:]) / 2
        ok = good[:-2] & good[1:-1] & good[2:]
        alt = (z[:-1] * z[1:] < 0) & (np.minimum(abs(z[:-1]), abs(z[1:])) >= 0.7) & ok[:-1] & ok[1:]
        both = alt[:-1] & alt[1:]
        une[2:-2] = np.maximum(une[2:-2], np.where(both, abs(z[1:-1]), 0))
    moved = good & (np.abs(f[:, :2]).max(1) >= 0.3)
    return out, une, moved


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    game = opt("--game", "1")
    os.environ.update(EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=opt("--mult", "2"), BENCH_CPU=opt("--cpu", "100"),
                      IE_SAVEDIR=opt("--save", "modtest/save" if game == "1" else "modtest/save_hz120"))
    if a[0].endswith(".npz"):                   # pictures of an earlier --out
        z = np.load(a[0])
        pics, deltas = z["pics"], z["deltas"]
    else:
        pics, deltas = grab(a[0], int(a[1]), a[2], game, opt("--orig", ""), "--nopatch" not in a)
    if opt("--out"):
        np.savez(opt("--out"), pics=pics, deltas=deltas)
    frm = int(opt("--from", "4"))
    h = pics.shape[1] // 2
    for n, z in (("top", pics[frm:, :h]), ("bottom", pics[frm:, h:, 40:360])):
        if "--" + ("bottom" if n == "top" else "top") in a:
            continue
        s, u, mv = swings(z)
        blocks = (u > 0).sum(0)
        print(f"{os.path.basename(a[0])} {a[2]} {n}: swings {int((s > 0).sum())} in {int(((s > 0).any((1, 2))).sum())}/{len(s)} "
              f"pictures, up to {s.max():.1f} px, "
              f"uneven {int((u > 0).sum())}, up to {u.max():.1f} px, of {int(mv.sum())} moving")
        if "--where" in a:
            print("\n".join("".join(f"{min(v, 99):3d}" if v else "  ." for v in r) for r in blocks))


if __name__ == "__main__":
    main()
