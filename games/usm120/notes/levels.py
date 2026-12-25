"""Every level of the game, opened by its number, without touching the save.

    .venv/bin/python games/usm120/notes/levels.py open [id ...]      a state of each level: out/usm120/st/lv<id>.mln, and a sheet
    .venv/bin/python games/usm120/notes/levels.py check [id ...]     10 s of the same buttons in each, original against codes

Needs tools/wm120/build.sh, and out/usm120/st/levels.mln: the level menu, made by host_scenes.py. The loader takes the number of the
level from 0x02143928, so it is enough to hold it there while the menu loads "the one chosen"."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))

LEVEL, STEPS = 0x02143928, 0x0213CF4C
OUT = os.path.join(ROOT, "out", "usm120")


def open_level(i):
    import wm
    m = wm.M("usm120", 1, 2, "levels")
    was, moving, n = m.r(STEPS), 0, 0
    for n in range(60 * 45):
        if moving < 5:
            m.w(LEVEL, i)
        m.f("A" if n % 90 in range(30, 38) and moving < 5 else 0)
        s = m.r(STEPS)
        moving = moving + 1 if s == was + 1 else 0 if s == was else moving
        was = s
        if moving >= 40:
            break
    m.save(f"lv{i}")
    m.shot(os.path.join(OUT, f"lv{i}.png"))
    print(f"level {i}: {'in play after' if moving >= 40 else 'NOT in play,'} {n / 60:.1f} s, number {m.r(LEVEL)}")


def buttons(seed, n):
    """By step: mostly forward, with jumps, blows, webs held and pulls. No Start: the pause is another test."""
    import random
    import wm
    r, a = random.Random(seed), [0] * n
    t = 5
    while t < n:
        d, k = r.randint(20, 120), r.choice(["RIGHT"] * 5 + ["LEFT"] * 3 + ["UP", "DOWN", "RIGHT+UP"])
        a[t:t + d] = [x | wm.keys(k) for x in a[t:t + d]]
        t += d
    t = 20
    while t < n:
        k, d = r.choice([("B", 5), ("B", 12), ("B", 40), ("A", 5), ("A", 5), ("A", 5), ("Y", 6), ("Y", 60), ("X", 6), ("L", 20), ("R", 20)])
        a[t:t + d] = [x | wm.keys(k) for x in a[t:t + d]]
        if k == "Y" and d == 60:
            a[t + 45:t + d] = [x | wm.KEY["UP"] for x in a[t + 45:t + d]]
        t += d + r.randint(4, 30)
    return [(x, None) for x in a[:n]]


def check(i, seed, secs=10):
    """Memory at the same steps and every picture. A word counts when it is neither the original's now nor one step later:
    bones are computed while the 3D is sent, which the codes do one step sooner."""
    import argparse
    import numpy as np
    import bench120 as b
    import wm
    g, st = wm.Game("usm120"), f"lv{i}"
    n, x4 = secs * 60, int(os.environ.get("ARM9", "4"))
    plan, lo, hi, runs = buttons(seed, n + 60), 0x160000 // 4, 0x3C0000 // 4, {}
    look = set(range(40, n - 10, 40))
    for name, codes, arm9 in (("o", False, x4), ("x", True, x4), ("o2", False, 2)):
        a, mem, pics, mark = argparse.Namespace(arm9=arm9, codes=os.environ.get("CODES")), {}, [], []

        def on_step(m, k):
            if k in look or (name != "x" and k - 1 in look):
                mem[k] = m.ram.view("<u4")[lo:hi].copy()
            mark.append(len(pics))
        real = b.machine

        def machine(*q):
            m = real(*q)
            f = m.f

            def ff(*z, **y):
                f(*z, **y)
                if name != "o2":
                    pics.append(m.screens())
            m.f = ff
            return m
        b.machine = machine
        _, steps = b.steps(g, a, st, codes, plan, secs, on_step)
        b.machine = real
        runs[name] = (mem, pics, steps, mark)
    mo, mx, m2 = (runs[q][0] for q in ("o", "x", "o2"))
    bad, own = {}, {}
    for k in sorted(look):
        if k in mo and k in mx and k + 1 in mo:
            ref = [mo[k], mo[k + 1]] + [m2[q] for q in (k, k + 1) if q in m2]
            d = np.nonzero(np.logical_and.reduce([mx[k] != q for q in ref]))[0]
            if len(d):
                bad[k] = (len(d), [hex(0x2000000 + 4 * (lo + int(q))) for q in d[:3]])
            if k in m2 and (mo[k] != m2[k]).sum():
                own[k] = int((mo[k] != m2[k]).sum())
    po, px = runs["o"][1], runs["x"][1]
    half, whole, new = [0, 0], [], [[0, 0], [0, 0]]
    for z, p in enumerate((po, px)):
        for s in (0, 1):
            new[z][s] = sum((u[s] != v[s]).any() for u, v in zip(p[40:], p[41:])) / (len(p) - 41) * 60 * (1 + z)
    even = [min(int((px[j] != q).sum()) for q in po[max(0, j // 2 - 4):j // 2 + 5]) for j in range(100, min(len(px), 2 * len(po)) - 10)]
    par = min((0, 1), key=lambda q: float(np.median(even[q::2])))
    whole = even[par::2]
    far, moving = [], 0
    dist = lambda u, v, s: float(np.abs(wm.rgb(u[s]).astype("i2") - wm.rgb(v[s])).mean())     # noqa: E731
    for j in range(101 + par, len(px) - 1, 2):
        for s in (0, 1):
            c = dist(px[j - 1], px[j + 1], s)
            if c > .05:
                moving += 1
                u, v = dist(px[j - 1], px[j], s), dist(px[j], px[j + 1], s)
                if max(u, v) > 1.05 * c + .05:
                    far.append((j, s, round(max(u, v) / c, 2)))
    out = os.path.join(OUT, f"check{i}_{seed}.png")
    worst = sorted(far, key=lambda q: -q[2])[:4]
    show = [px[q + e] for q, _, _ in worst for e in (-1, 0, 1)] or [px[int(q)] for q in np.linspace(60, len(px) - 1, 12)]
    wm.sheet(show, out, 12)
    wm.sheet([px[int(q)] for q in np.linspace(60, len(px) - 1, 10)], out.replace("check", "seen"), 10)
    print(f"| {i} | {runs['o'][2]} / {runs['x'][2]} | {len(set(mo) & set(mx) & look)}, {len(bad)} | {max(own.values()) if own else 0} | "
          f"{new[0][0]:.0f}, {new[0][1]:.0f} / {new[1][0]:.0f}, {new[1][1]:.0f} | {sum(q == 0 for q in whole)} of {len(whole)}, {int(np.median(whole))}, {max(whole)} | "
          f"{len(far)} of {moving} |" + (f"  memory {dict(list(bad.items())[:4])}" if bad else "") + (f"  halfway {worst}" if far else ""), flush=True)


def main():
    what, ids = sys.argv[1], [int(x) for x in sys.argv[2:]] or list(range(27))
    if what == "one":
        return open_level(ids[0])
    if what == "check1":
        return check(*ids)
    if what == "check":
        print("| level | steps, original / 120 | memory: steps compared, unequal | original x4 and x2 against each other | new pictures/s of both "
              "screens, original / 120 | whole: equal, median and worst px | halfway: further than the neighbours |\n|---|---|---|---|---|---|---|")
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
            for r in ex.map(lambda i: subprocess.run([sys.executable, __file__, "check1", str(i), os.environ.get("SEED", "1")], capture_output=True, text=True), ids):
                print(r.stdout.strip() or r.stderr[-300:], flush=True)
        return
    with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex:
        for r in ex.map(lambda i: subprocess.run([sys.executable, __file__, "one", str(i)], capture_output=True, text=True), ids):
            print(r.stdout.strip() or r.stderr[-300:], flush=True)
    from PIL import Image
    ims = [Image.open(os.path.join(OUT, f"lv{i}.png")) for i in ids if os.path.exists(os.path.join(OUT, f"lv{i}.png"))]
    w = Image.new("RGB", (260 * 10, 388 * ((len(ims) + 9) // 10)))
    for k, q in enumerate(ims):
        w.paste(q, (k % 10 * 260, k // 10 * 388))
    w.resize((w.width * 7 // 10, w.height * 7 // 10)).save(os.path.join(OUT, "levels.png"))


if __name__ == "__main__":
    main()
