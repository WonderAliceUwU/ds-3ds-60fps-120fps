"""Watches the pictures in between with the patch, from the start of three messages of every scenario (patch only, nothing stored but the bad ones).
    look.py run SCENARIO [STEPS] | look.py all [STEPS] | look.py report
odd: a tile of 16x16 whose mean colour is out of what the pictures before and after have, by more than 12 levels.
stuck: a tile that changes in 5 steps in a row or more, and never between them."""
import os
import pickle
import subprocess
import sys

import numpy as np

sys.path.insert(0, "games3ds/aa4/notes")
OUT = "out/aa4/look"
SCR = 0x3DF544


def tiles(x):
    h, w = x.shape[0] // 16, x.shape[1] // 16
    return x[:h * 16, :w * 16].reshape(h, 16, w, 16, 3)


def run(n, steps):
    from aa4 import AA4
    from PIL import Image
    g = AA4(f"lk{n}", fps=120)
    m, total = 0x80, 1
    while m < 0x80 + total:
        if (n, m) == (17, 0x8F):  # entered from nowhere it hangs the game, the original too
            m += 1
            continue
        g.load("out/aa4/episel.st", patch=True)
        g.jump(n, m)
        c0, t, held, streak, best = None, 0, None, None, None
        mult, g.mult = g.mult, 1
        P = M = None
        odd, stuck, cnt, moving = [], {}, 0, 0
        while cnt < steps and t < (steps + 600) * 2:
            c = g.read(0x3DE8F4)
            if c0 is None:
                if g.read(SCR + 0x4A, "u16") == m and g.read(0x3DEA45, "u8") == n and g.read(0x3DE8FD, "u8") == 1:
                    c0, total = c, g.messages()
                    g.started()
                    g.draw(True)
                elif t > 1400:
                    break
            key = "A" if c0 and (c - c0) % 15 < 3 else None
            g.step(held)
            held = key
            t += 1
            if c0 is None or not g.fb:
                continue
            d, w, h, p = g.fb
            x = np.frombuffer(d, np.uint8).reshape(h, p)[:, :w * 4].reshape(h, w, 4)[:, :, :3].copy()
            late = (g.read(0x52A0C8 + 0x154) - g.read(0x535F7C)) & 0xFFFFFFFF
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
                streak = np.where(no, (streak if streak is not None else 0) + 1, np.where(ch, 0, 0))
                for y, xx in zip(*np.nonzero(streak >= 5)):
                    stuck[(int(y), int(xx))] = max(stuck.get((int(y), int(xx)), 0), int(streak[y, xx]))
                    first = stuck.setdefault("first", cnt)
                A, B, Z = (q.astype(np.float32).mean((1, 3)) for q in (a, b, z))
                o = np.maximum(np.minimum(A, Z) - B, B - np.maximum(A, Z)).max(-1)
                if o.max() > 12:
                    odd.append((float(o.max()), int((o > 12).sum()), cnt))
                    if best is None or o.sum() > best:
                        best = float(o.sum())
                        Image.fromarray(np.concatenate([P, M, x], 1)[:, :, ::-1]).save(f"{OUT}/{n:02d}_{m:02x}_odd.png")
                if stuck and stuck["first"] == cnt:
                    Image.fromarray(np.concatenate([P, M, x], 1)[:, :, ::-1]).save(f"{OUT}/{n:02d}_{m:02x}_stuck.png")
            else:
                streak = None if streak is None else streak * 0
            P, M = x, None
        g.draw(False)
        g.mult = mult
        pickle.dump((cnt, moving, odd, stuck), open(f"{OUT}/{n:02d}_{m:02x}.pkl", "wb"))
        m += max(1, total // 3)  # three per scenario; drawing is slow
    os._exit(0)


def report():
    N = [0, 0, 0]
    for f in sorted(x for x in os.listdir(OUT) if x.endswith("pkl")):
        cnt, moving, odd, stuck = pickle.load(open(f"{OUT}/{f}", "rb"))
        N[0] += cnt
        N[1] += moving
        N[2] += len(odd)
        s = [k for k in stuck if k != "first"]
        if len(s) > 1 or odd:
            y, x = ([k[0] for k in s], [k[1] for k in s]) if s else ([0], [0])
            print(f[:5], "steps", cnt, "odd", len(odd), [(round(a), b, c) for a, b, c in sorted(odd, reverse=True)[:2]],
                  "stuck", len(s), f"x {min(x) * 16}-{max(x) * 16 + 15} y {min(y) * 16}-{max(y) * 16 + 15} from step {stuck.get('first')}" if s else "")
    print("steps drawn", N[0], "with movement", N[1], "odd", N[2])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    k = int(sys.argv[3 if sys.argv[1] == "run" else 2]) if len(sys.argv) > (3 if sys.argv[1] == "run" else 2) else 350
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), k)
    if sys.argv[1] == "all":
        jobs, ps = list(range(20)), []
        while jobs or ps:
            ps = [p for p in ps if p.poll() is None]
            while jobs and len(ps) < 2:
                ps.append(subprocess.Popen([sys.executable, __file__, "run", str(jobs.pop(0)), str(k)], stdout=subprocess.DEVNULL))
            if ps:
                ps[0].wait()
    report()
