"""Find values that count updates instead of time: same state continued at 60 and at 120, whole heap compared.

    python games3ds/aa5/notes/rates.py STATE [WARMUP=10] [WINDOW=20] [KEYS]

A word (int32 or float) that moves by a constant amount per window in both runs is a clock or a counter. Ratio 1 =
follows real time (right). Ratio 2 = counts updates: wrong if anything visible or timed hangs from it. Prints the
ratio-2 words with the vtable of the object they are in (nearest word before them that points into .rodata).
"""
import ctypes as C
import json
import os
import subprocess
import sys

sys.path.insert(0, "games3ds/aa5/notes")
import numpy as np

LO, HI = 0x08000000, 0x0C000000
BSS = (0x51B000, 0x5D4000)  # from the bench stub, whose own update counter (0x51BF20) must always be found


def snap(g):
    pt = g._pt or (g.host(LO) and g._pt)
    out = []
    for lo, hi in (BSS, (LO, HI)):
        tab = np.ctypeslib.as_array((C.c_uint64 * ((hi - lo) >> 12)).from_address(pt + 8 * (lo >> 12)))
        buf = np.zeros(hi - lo, np.uint8)
        for i in np.flatnonzero(tab):
            C.memmove(buf.ctypes.data + (int(i) << 12), int(tab[i]), 0x1000)
        out.append(buf)
    return np.concatenate(out).view("<u4")


def one(st, fps, warm, win, keys, dest):
    from aa5 import AA5
    g = AA5(f"rates{fps}_{os.getpid()}", fps=fps)
    g.load(st, fps)
    g.hook(g.SLOT)
    r = []
    for n in (warm, win, win):
        for i in range(n):
            g.step(keys if keys and i < 6 and n == warm else None)
        r.append((snap(g), g.updates()))
    np.save(dest, np.stack([x[0] for x in r]))
    print(json.dumps([x[1] for x in r]))
    import shutil
    shutil.rmtree(f"out/aa5/save_{g.tag}", ignore_errors=True)
    os.rmdir(g.dir)


def addr(i):
    n = (BSS[1] - BSS[0]) // 4
    return BSS[0] + 4 * i if i < n else LO + 4 * (i - n)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "-one":
        one(a[1], float(a[2]), int(a[3]), int(a[4]), a[5] or None, a[6])
        sys.exit()
    st, warm, win, keys = (a + [10, 20, ""][len(a) - 1:])[:4]
    f = [f"out/aa5/rates_{os.getpid()}_{m}.npy" for m in (60, 120)]
    p = [subprocess.Popen([sys.executable, __file__, "-one", st, str(m), str(warm), str(win), keys, d],
                          stdout=subprocess.PIPE, text=True) for m, d in zip((60, 120), f)]
    u = [json.loads(x.communicate()[0].splitlines()[-1]) for x in p]
    A, B = (np.load(x) for x in f)
    for x in f:
        os.remove(x)
    print("updates per window: original", np.diff(u[0]), "120", np.diff(u[1]))
    k60, k120 = np.diff(u[0]), np.diff(u[1])
    res, good = [], 0
    for kind in ("int", "float"):
        if kind == "int":
            a, b = A.astype(np.int64), B.astype(np.int64)
            da, db = np.diff(a, axis=0), np.diff(b, axis=0)
            small = (abs(da) < 1 << 16).all(0) & (abs(db) < 1 << 16).all(0)
        else:
            with np.errstate(all="ignore"):
                a, b = (np.nan_to_num(x.view("<f4").astype(np.float64), nan=0, posinf=0, neginf=0) for x in (A, B))
            da, db = np.diff(a, axis=0), np.diff(b, axis=0)
            small = (abs(a) < 1e7).all(0) & (abs(b) < 1e7).all(0) & (abs(da) > 1e-4).all(0)
        mv = small & (da != 0).all(0) & (db != 0).all(0)
        ra, rb = da / k60[:, None], db / k120[:, None]  # change per update
        with np.errstate(all="ignore"):
            ca = abs(ra[0] - ra[1]) <= 0.06 * abs(ra[0])
            cb = abs(rb[0] - rb[1]) <= 0.06 * abs(rb[0])
            per_update = mv & ca & cb & (abs(ra[0] - rb[0]) <= 0.06 * abs(ra[0]))
            per_time = mv & (abs(da - db) <= 0.06 * abs(da) + (1 if kind == "int" else 0)).all(0) & ~per_update
        good += int(per_time.sum())
        for i in np.flatnonzero(per_update):
            j = i
            while j > i - 0x400 and not 0x51C000 <= A[0][j] < 0x568000:
                j -= 1
            res.append((addr(int(i)), kind, float(ra[0][i]), int(A[0][j]) if j > i - 0x400 else 0, 4 * int(i - j), float(a[2][i])))
        if kind == "float":  # curves: easing by a fraction per update gets ahead at 120
            ta, tb = a[2] - a[0], b[2] - b[0]
            step = np.maximum(abs(da) / k60[:, None], 0).max(0)
            far = mv & ~per_update & ~per_time & (abs(a[0] - b[0]) < 3 * step + 1e-3) & (abs(a[2] - b[2]) > 3 * step) & \
                (np.sign(ta) == np.sign(tb)) & ((abs(tb) > 1.25 * abs(ta)) | (abs(tb) < 0.8 * abs(ta)))
            curves = [(addr(int(i)), float(a[0][i]), float(a[2][i]), float(b[2][i])) for i in np.flatnonzero(far)]
    print("curves apart at the same moment:", len(curves), [(hex(x[0]),) + tuple(round(y, 3) for y in x[1:]) for x in curves[:12]])
    print("words that follow time:", good, " that count updates:", len(res))
    seen = {}
    for r in res:
        seen.setdefault((r[1], round(r[2], 3), r[3], r[4]), []).append(r)
    for (kind, step, vt, off), l in sorted(seen.items(), key=lambda x: -len(x[1]))[:40]:
        print(f"{len(l)}x {kind} {step:+g}/update at vt {vt:#x}+{off:#x}  e.g. {l[0][0]:#x} = {l[0][5]:g}")
