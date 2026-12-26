"""Does everything move as fast and as far at 120? The same state continued at 30 and at 120, every float of the heap looked at 30
times a second: typical change between looks (speed) and spread (how far it goes, only printed: it depends on the moment). Unlike rates.py it also covers things that swing,
ease or are random, such as hair chains.

    python games3ds/aa6/notes/speeds.py STATE [LOOKS=120]

Prints, per class and offset, the words whose speed differs by more than a third."""
import json
import os
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import numpy as np
from rates import BSS, addr, snap


def names():
    c = json.load(open("out/aa6/classes.json"))
    return {v[1] + d: k for d in (0, -4) for k, v in c.items()}


def one(st, fps, n, dest):
    from aa6 import AA6
    g = AA6(f"speeds{fps}_{os.getpid()}", fps=fps)
    g.load(st, fps)
    g.go(10)
    k = (BSS[1] - BSS[0]) // 4
    s0 = snap(g)
    prev = s0.view("<f4").copy()
    with np.errstate(all="ignore"):
        ok = np.isfinite(prev) & (abs(prev) < 1e5) & ((abs(prev) > 1e-6) | (prev == 0))
        ch = []; cnt = np.zeros(len(prev), np.int16)
        sm = np.zeros(len(prev), np.float32); sq = np.zeros(len(prev), np.float32)
        first = np.where(ok, prev, 0)
        for _ in range(n):
            g.go(2)
            x = snap(g).view("<f4")
            ok &= np.isfinite(x) & (abs(x) < 1e5) & ((abs(x) > 1e-6) | (x == 0))
            d = abs(x - prev)
            d[~ok] = 0
            i = np.flatnonzero(d > 0)
            ch.append((i.astype(np.int32), d[i]))
            cnt += d > 0
            y = np.where(ok, x - first, 0)
            sm += y; sq += y * y
            prev = x.copy()
    # typical step (median of the changes): a jump back to 0 or a pause does not disturb it
    i, d = (np.concatenate(c) for c in zip(*ch))
    o = np.lexsort((d, i)); i, d = i[o], d[o]
    u, at, c = np.unique(i, return_index=True, return_counts=True)
    mv = np.zeros(len(prev), np.float32)
    mv[u] = d[at + c // 2]
    me = np.bincount(i, d, len(prev)) / n
    np.savez(dest, s0=s0, ok=ok, mv=mv, me=me, cnt=cnt, sd=np.sqrt(np.maximum(sq / n - (sm / n) ** 2, 0)))


if __name__ == "__main__":
    st, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 120
    f = [f"out/aa6/speeds_{os.getpid()}_{m}.npz" for m in (30, 120)]
    pids = []
    for m, d in zip((30, 120), f):
        p = os.fork()
        if not p:
            one(st, m, n, d)
            os._exit(0)
        pids.append(p)
    for p in pids:
        os.waitpid(p, 0)
    A, B = (dict(np.load(x)) for x in f)
    for x in f:
        os.remove(x)
    s0, N = A["s0"], names()
    use = A["ok"] & B["ok"] & (A["cnt"] > n // 4) & (B["cnt"] > n // 4) & (A["sd"] > 1e-3) & (B["sd"] > 1e-3)
    e = B["me"][use] / np.maximum(A["me"][use], 1e-9)
    r, q = B["mv"][use] / A["mv"][use], B["sd"][use] / A["sd"][use]
    idx = np.flatnonzero(use)
    print(f"{st}: {len(idx)} moving values; speed ratio median {np.median(r):.3f}, within a third {np.mean((r > .75) & (r < 1.33)):.1%}")
    bad = np.flatnonzero(((r < .75) & (e < .75)) | ((r > 1.33) & (e > 1.33)))  # typical and mean step both off
    G = {}
    for b in bad:
        i = int(idx[b]); j = i
        while j > i - 0x400 and not 0x5DC000 <= s0[j] < 0x650000:
            j -= 1
        k = N.get(int(s0[j]), hex(int(s0[j]))) if j > i - 0x400 else "?"
        G.setdefault(k, []).append((4 * (i - j), addr(i), r[b], q[b], A["mv"][i], A["sd"][i]))
    for k, l in sorted(G.items(), key=lambda x: -len(x[1]))[:25]:
        l.sort(key=lambda x: -abs(np.log(x[2])))
        print(f"  {k}: {len(l)}", *[f"+{o:#x}@{a:#x} speed x{x:.2f} spread x{y:.2f} (sd {sd:.3g})" for o, a, x, y, m, sd in l[:4]], sep="\n      ")
