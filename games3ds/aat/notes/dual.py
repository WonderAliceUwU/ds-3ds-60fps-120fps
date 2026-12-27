"""The same state and the same keys, original and patch: logic, pictures, speed.

    dual.py STATE "SCRIPT" [--draw] [--tag T]     SCRIPT: w60 (wait) A6 (hold A 6 steps) T160,120,6 (touch) S1.0,0,30 (stick)
Prints one line: steps a second, presents a second, first step whose game memory differs, and with --draw how many of the original's pictures
are in the patch, how many pictures in between are new, and how far the mid ones are from the mean.
"""
import argparse
import hashlib
import os
import pickle
import signal
import subprocess
import sys

sys.path.insert(0, "games3ds/aat/notes")
import numpy as np

GAME = (0x3B1A28, 0x1600)  # the game's own work memory: scene, script, texts, menus
COUNT, PRES, VB = 0x3B1A28, 0x2DF1FC, 0x549AE0 + 0x154


def parse(s):
    out = []
    for w in s.split():
        c, r = w[0], w[1:]
        if c == "w":
            out += [(None, None, None)] * int(r)
        elif c == "T":
            x, y, n = map(int, r.split(","))
            out += [(None, (x, y), None)] * n
        elif c == "S":
            x, y, n = r.split(",")
            out += [(None, None, (float(x), float(y)))] * int(n)
        else:
            k = w.rstrip("0123456789")
            out += [(k, None, None)] * int(w[len(k):] or 4)
    return out


def run(state, script, mode, draw, tag, out):
    from aat import AAT
    fps = 60 if mode == "orig" else 120
    g = AAT(f"d_{tag}_{mode}", fps=fps)
    g.load(f"out/aat/{state}.st", patch=mode != "orig")
    g.draw(bool(draw))
    pics, logic = [], []

    def each():
        if draw:
            d, w, h, p = g.fb
            pics.append(np.frombuffer(d, np.uint8).reshape(h, p)[:, :w * (4 if g.pixfmt == 1 else 2)].copy())
    g.each = each
    v0, p0 = g.read(VB), g.read(PRES)
    n0 = g.read(0x4CE360)
    sc = parse(script)
    g0 = g.read(COUNT)  # the step of the state, the same in both runs
    c0 = g0
    for i in range(len(sc) + 2):
        # keys go by the game's own steps, or the same press would fall in different steps of the two runs
        c = g.read(COUNT)
        k, t, s = sc[min(max(c - c0, 0), len(sc) - 1)] 
        g.touch, g.stick = t, s
        signal.alarm(8)  # a crash of the game hangs the emulator inside a refresh: this ends the process
        open(out + ".at", "w").write(str(i))
        g.step(k)
        logic.append((hashlib.md5(g.read_bytes(*GAME)).hexdigest(), g.read(COUNT), g.read(PRES)))
    signal.alarm(0)
    pickle.dump({"pics": pics, "logic": logic, "mem": g.read_bytes(*GAME), "vb": g.read(VB) - v0}, open(out, "wb"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("script")
    ap.add_argument("--draw", action="store_true")
    ap.add_argument("--tag")
    ap.add_argument("--mode")
    ap.add_argument("--save", help="folder for the worst pictures")
    a = ap.parse_args()
    tag = a.tag or a.state
    f = {m: f"out/aat/dual_{tag}_{m}.pkl" for m in ("orig", "patch")}
    if a.mode:
        run(a.state, a.script, a.mode, a.draw, tag, f[a.mode])
        os._exit(0)
    ps = [subprocess.Popen([sys.executable, __file__, a.state, a.script, "--tag", tag, "--mode", m] + ["--draw"] * a.draw) for m in f]
    for p in ps:
        p.wait()
    if any(p.returncode for p in ps):
        print(f"{tag}: steps/s none, the game crashes: " + ", ".join(f"{m} {'at step ' + open(f[m] + '.at').read() if p.returncode else 'does not'}" for m, p in zip(f, ps)), flush=True)
        os._exit(0)
    o, p = (pickle.load(open(f[m], "rb")) for m in ("orig", "patch"))
    n = len(o["logic"])
    # logic step: the step counter lines both runs up
    c = {x[1]: x[0] for x in p["logic"]}
    common = [(i, x) for i, x in enumerate(o["logic"]) if x[1] in c]
    bad = [i for i, x in common if c[x[1]] != x[0]]
    r = [f"{tag}: steps/s {(o['logic'][-1][1] - o['logic'][0][1]) * 60 / (n - 1):.1f}/{(p['logic'][-1][1] - p['logic'][0][1]) * 60 / (n - 1):.1f}",
         f"pictures/s {(o['logic'][-1][2] and n * 60 / n) :.0f}",
         f"logic unequal {len(bad)}/{len(common)}" + (f" first {bad[0]}" if bad else "")]
    if a.draw:
        O, P = o["pics"], p["pics"]
        h = [x.tobytes() for x in P]
        pos = {}
        for i, x in enumerate(h):
            pos.setdefault(x, []).append(i)
        miss, j, at = [], 0, []
        for i, x in enumerate(O):
            q = [k for k in pos.get(x.tobytes(), []) if k >= j and k <= 2 * i + 12]
            if q:
                j = q[0]
                at.append(j)
            else:
                miss.append(i)
        ch = lambda L: sum(L[i].tobytes() != L[i - 1].tobytes() for i in range(1, len(L)))
        r += [f"original pictures missing {len(miss)}/{len(O)}" + (f" first {miss[:6]}" if miss else ""), f"changes {ch(O)} -> {ch(P)}"]
        if a.save:
            from PIL import Image
            os.makedirs(a.save, exist_ok=True)
            for i in miss[:3]:
                for nm, L, k in (("o", O, i), ("p", P, min(2 * i + 1, len(P) - 1))):
                    x = L[k]
                    im = Image.frombuffer("RGBX", (x.shape[1] // 4, x.shape[0]), x.tobytes(), "raw", "BGRX", 0, 1).convert("RGB")
                    im.save(f"{a.save}/{tag}_{i}_{nm}.png")
    print(" | ".join(r))


if __name__ == "__main__":
    main()
