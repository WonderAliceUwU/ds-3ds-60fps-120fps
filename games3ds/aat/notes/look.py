"""Watches the pictures in between with the patch, in the places of survey.py (patch only, nothing stored but the bad ones).
    look.py all first|deep [JOBS] [STEPS] | look.py report first|deep
odd: a tile of 16x16 whose mean colour is out of what the pictures before and after have, by more than 12 levels.
stuck: a tile that changes in 5 steps in a row or more, and never between them."""
import glob
import os
import pickle
import shutil
import sys

import numpy as np

sys.path.insert(0, "games3ds/aat/notes")
import pool
import survey
COUNT, SKIP = survey.COUNT, 300


def tiles(x):
    h, w = x.shape[0] // 16, x.shape[1] // 16
    return x[:h * 16, :w * 16].reshape(h, 16, w, 16, 3)


def watch(g, steps, out):
    """from here on, refresh by refresh (g.mult = 1)"""
    from PIL import Image
    g.draw(True)
    cnt = moving = t = 0
    streak = best = P = M = None
    odd, stuck, vars_ = [], {}, 0
    while cnt < steps and t < (steps + 300) * 2:
        if not survey.alive(g):
            break
        t += 1
        vars_ = vars_ or g.read(0x555FF4)
        if not g.fb or not vars_:
            continue
        d, w, h, p = g.fb
        x = np.frombuffer(d, np.uint8).reshape(h, p)[:, :w * 4].reshape(h, w, 4)[:, :, :3].copy()
        late = (g.read(survey.REFRESH) - g.read(vars_ + 124)) & 0xFFFFFFFF
        if late != 1:
            M = x if late == 0 or late > 0x80000000 else None
            if M is None:
                P = None  # a step without a picture in between (a load): what follows is not compared with it
            continue
        cnt += 1
        if P is not None and M is not None and (P != x).any():
            moving += 1
            a, b, z = (tiles(q) for q in (P, M, x))
            ch = (a != z).any((1, 3, 4))
            no = ch & (~(b != a).any((1, 3, 4)) | ~(b != z).any((1, 3, 4)))
            streak = np.where(no, (streak if streak is not None else 0) + 1, 0)
            for y, xx in zip(*np.nonzero(streak >= 5)):
                stuck[(int(y), int(xx))] = max(stuck.get((int(y), int(xx)), 0), int(streak[y, xx]))
                stuck.setdefault("first", cnt)
            A, B, Z = (q.astype(np.float32).mean((1, 3)) for q in (a, b, z))
            o = np.maximum(np.minimum(A, Z) - B, B - np.maximum(A, Z)).max(-1)
            if o.max() > 12:
                odd.append((float(o.max()), int((o > 12).sum()), cnt))
                if best is None or o.sum() > best:
                    best = float(o.sum())
                    Image.fromarray(np.concatenate([P, M, x], 1)[:, :, ::-1]).save(f"{out}_odd.png")
            if stuck and stuck["first"] == cnt:
                Image.fromarray(np.concatenate([P, M, x], 1)[:, :, ::-1]).save(f"{out}_stuck.png")
        else:
            streak = None if streak is None else streak * 0
        P, M = x, None
    g.draw(False)
    pickle.dump((cnt, moving, odd, stuck), open(f"{out}.pkl", "wb"))


def run(which, todo, steps):
    from aat import AAT
    g = AAT(f"lk{which}{os.getpid()}", fps=120)
    for i in todo:
        gm, sc, m = survey.places(which)[i]
        pool.at(i)
        g.load(f"out/aat/episel{gm}.st", patch=True)
        g.bot()
        ok = survey.enter(g, gm, sc, m, 2)
        g.mult = 1
        for _ in range(SKIP * 2):  # the start of a scene is often black
            ok = ok and survey.alive(g)
        if ok:
            watch(g, steps, f"out/aat/look/{which}/{gm}_{sc:02d}_{int(m * 100 if m < 1 else m):02d}")
        g.mult = 2
    shutil.rmtree(f"out/aat/save_{g.tag}", ignore_errors=True)
    os._exit(0)


def report(which):
    N = [0, 0, 0, 0]
    for f in sorted(glob.glob(f"out/aat/look/{which}/*.pkl")):
        cnt, moving, odd, stuck = pickle.load(open(f, "rb"))
        N[0] += cnt
        N[1] += moving
        N[2] += len(odd)
        N[3] += 1
        s = [k for k in stuck if k != "first"]
        if len(s) > 1 or odd:
            y, x = ([k[0] for k in s], [k[1] for k in s]) if s else ([0], [0])
            print(os.path.basename(f)[:-4], "steps", cnt, "odd", len(odd), [(round(a), b, c) for a, b, c in sorted(odd, reverse=True)[:2]],
                  "stuck", len(s), f"x {min(x) * 16}-{max(x) * 16 + 15} y {min(y) * 16}-{max(y) * 16 + 15} from step {stuck.get('first')}" if s else "")
    print("places", N[3], "steps drawn", N[0], "with movement", N[1], "odd", N[2])


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "run":
        run(a[2], [int(x) for x in a[4].split(",")], int(a[3]))
    if a[1] == "all":
        shutil.rmtree(f"out/aat/look/{a[2]}", ignore_errors=True)
        os.makedirs(f"out/aat/look/{a[2]}")
        n, k = int(a[3]) if len(a) > 3 else 4, a[4] if len(a) > 4 else "60"
        pool.run(lambda L: [sys.executable, __file__, "run", a[2], k, ",".join(map(str, L))], len(survey.places(a[2])), n, stall=150)
    report(a[2])
