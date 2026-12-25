"""Height gained by jumping again and again on a wall (state symwall, RIGHT held, B held H steps every P): original against the codes.

    .venv/bin/python games/wos/notes/walljump.py [steps] ["P,H P,H ..."] [codes file of F=2] [of F=4]
"""
import os
import sys
import multiprocessing as mp
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from codes import read_codes  # noqa: E402

X, Y, GC = 0x022A4EA0, 0x022A4EA4, 0x02296248


def run(a):
    from ds import Emu
    F, P, H, n, path = a
    e = Emu(os.path.join(ROOT, "roms", "Spider-Man - Web of Shadows.nds"))
    e.load_state(os.path.join(ROOT, "games/wos/states/symwall.dst"))
    e.set_codes(read_codes(path) if path else [])
    e.step()
    e.set_codes([])         # they stay written: nothing loads here
    g0, y0, x0, out = e.read(GC), e.read(Y, "s32"), e.read(X, "s32"), []
    k = frames = 0
    while k < n and frames < n * F * 3 + 60:
        s = e.read(GC) - g0
        k = s // F
        if k > len(out) - 1:
            out.append((e.read(X, "s32") - x0, e.read(Y, "s32") - y0))
        e.step(["RIGHT"] + (["B"] if k >= P and k % P < H else []))
        frames += 1
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 240
    pairs = [tuple(map(int, q.split(","))) for q in (sys.argv[2] if len(sys.argv) > 2 else "12,9 16,12 24,20 10,7 20,15 6,3").split()]
    f2 = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "games/wos/codes.txt")
    f4 = sys.argv[4] if len(sys.argv) > 4 else os.path.join(ROOT, "games/wos120/codes.txt")
    jobs = [(F, P, H, n, p) for P, H in pairs for F, p in ((1, None), (2, f2), (4, f4))]
    with mp.Pool(6, maxtasksperchild=1) as pool:     # the emulator dies if opened twice
        res = pool.map(run, jobs, 1)
    for i, (P, H) in enumerate(pairs):
        r = res[3 * i:3 * i + 3]
        print(f"P{P} H{H}: highest, original / 60 / 120:", " / ".join(str(max(y for _, y in q) // 1000) for q in r))
