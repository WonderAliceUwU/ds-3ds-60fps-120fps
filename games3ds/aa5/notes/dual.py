"""Same state, same actions at the same moments, at 60 and at 120: script commands, updates, pictures side by side.

    python games3ds/aa5/notes/dual.py NAME STATE "w60 A w30 T160,120 s DOWN w20 s" [FPS,FPS]

wN = wait N VBlanks, T = touch (bottom screen), H = hold: Hx,y,N touch or HKEY,N key for N VBlanks, Dx,y,x2,y2,N = drag with the pen in N VBlanks, Cx,y,N = circle pad (-1..1, y down) for N VBlanks, s = picture (5 VBlanks), @NAME = open a screen of AA5.AREAS, other words = press a key. A press or
touch lasts 5 VBlanks. Picture k of both runs is taken at the same VBlank: out/aa5/dual_NAME.png has the original on
top and 120 below. States: out/aa5/NAME_60.st (end of the original run), out/aa5/NAME_120.st.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, "games3ds/aa5/notes")


def run(name, st, fps, acts):
    from aa5 import AA5
    g = AA5(f"{name}_{fps}", fps=fps)
    g.load(st, float(fps))
    g.hook(g.SLOT)
    g.log_script()
    v, ev, pics, u0 = 0, [], 0, g.updates()

    def go(n, key=None, touch=None):
        nonlocal v
        g.touch = touch
        for _ in range(n):
            g.step(key)
            v += 1
            ev.extend((v,) + x for x in g.events())
        g.touch = None
    for a in acts.split():
        if a[0] == "w" and a[1:].isdigit():
            go(int(a[1:]))
        elif a[0] == "T":
            go(5, touch=tuple(map(int, a[1:].split(","))))
        elif a.startswith("@"):  # @load, @extra ...: open that screen of the game
            g.area(a[1:])
        elif a[0] == "D" and "," in a:
            def one():
                nonlocal v
                v += 1
                ev.extend((v,) + x for x in g.events())
            g.drag(*map(int, a[1:].split(",")), after=one)
        elif a[0] == "C" and "," in a:
            x, y, n = a[1:].split(",")
            g.stick = (float(x), float(y))
            go(int(n))
            g.stick = None
        elif a[0] == "H":
            p = a[1:].split(",")
            go(int(p[-1]), *((None, (int(p[0]), int(p[1]))) if len(p) == 3 else (p[0],)))
        elif a == "s":
            g.draw(True)
            go(5)
            g.draw(False)
            g.screenshot(f"{g.dir}/{pics:02d}.png")
            pics += 1
        else:
            go(5, a)
    g.save_state(f"out/aa5/{name}_{fps}.st")
    print(json.dumps({"ev": ev, "pics": pics, "vb": v, "upd": g.updates() - u0}))


if __name__ == "__main__":
    if sys.argv[1] == "-one":
        run(*sys.argv[2:])
        sys.exit()
    name, st, acts = sys.argv[1:4]
    F = (sys.argv[4] if len(sys.argv) > 4 else "60,120").split(",")
    R = []
    for p in [subprocess.Popen([sys.executable, __file__, "-one", name, st, f, acts], stdout=subprocess.PIPE, text=True) for f in F]:
        R.append(json.loads(p.communicate()[0].splitlines()[-1]))
    from PIL import Image
    n = R[0]["pics"]
    if n:
        w = min(200, 1600 // n)
        W = Image.new("RGB", (w * n, w * 6 // 5 * len(F)))
        for y, f in enumerate(F):
            for x in range(n):
                W.paste(Image.open(f"out/aa5/{name}_{f}/{x:02d}.png").resize((w, w * 6 // 5)), (x * w, y * (w * 6 // 5)))
        W.save(f"out/aa5/dual_{name}.png")
    skip = (800, 801, 70, 71)
    E = [[tuple(e) for e in r["ev"] if e[1] not in skip] for r in R]
    print(name, "updates/s:", *(f"{f}: {r['upd'] * 60 / r['vb']:.1f}" for f, r in zip(F, R)), "VBlanks", R[0]["vb"])
    if len(R) == 2:
        k = 0
        while k < min(map(len, E)) and E[0][k][1:] == E[1][k][1:]:
            k += 1
        print(" commands", len(E[0]), len(E[1]), "equal", k, "| VBlank original/120:",
              " ".join(f"E{a[1]:03d}@{a[0]}{b[0] - a[0]:+d}" for a, b in list(zip(*E))[:k][:60]))
        if k < max(map(len, E)):
            print("  then", E[0][k:k + 4], "against", E[1][k:k + 4])
