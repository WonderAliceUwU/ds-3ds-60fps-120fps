"""What still runs at the wrong speed? Every halfword of RAM in several scenes, original against the patch.

    .venv/bin/python games/sm3/notes/rates.py <2|4> [scene ...]

Needs `build_codes.py <F> --bench`. Reads RAM once per original step and lists the values that change steadily
in both runs but whose total change is at least 1.5 times larger (or 1.5 times smaller) with the patch."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import numpy as np  # noqa: E402

LO, HI, G = 0x020C0000, 0x023AA700, 0x02133CB8
TAPS = [[1, 2, 218, 150, 218, 150], [18, 2, 218, 150, 218, 150]]
# scene: state, first and last original step recorded, keys, touches (in original steps)
SCENES = {
    "idle": (1, 10, 60, [], []),
    "swing": (1, 6, 70, [[0, 4, "UP"], [5, 200, "RIGHT"]], []),
    "swing2": (3, 2, 40, [[0, 60, "RIGHT"]], []),
    "fight": (2, 5, 65, [], [[2 + 15 * i, 5, 60, 100, 200, 100] for i in range(3)]),
    "mission": (5, 60, 120, [[40, 300, "RIGHT"]], TAPS),
    "fire": (5, 60, 120, [[40, 300, "LEFT"]], TAPS),
    "wall": (10, 5, 45, [[4, 30, "UP"]], []),
    "pull": (7, 5, 60, [], [[2, 1, 128, 100, 128, 100], [10, 1, 200, 100, 200, 100], [12, 1, 200, 100, 200, 100],
                            [20, 3, 200, 100, 60, 100]]),
}


def record(scene, F, out):
    import test as T
    state, a, b, keys, touch = SCENES[scene]
    emu = T.Emu(json.load(open("games/sm3/game.json"))["rom"])
    emu.load_state(f"games/sm3/states/{state}.dst")
    emu.set_codes(T.read_codes(f"out/sm3bench{F}/codes.txt") if F > 1 else [])
    g0, rows, last = emu.read(G), [], -1
    for _ in range((b + 30) * max(2, F) * 2):
        g = emu.read(G) - g0
        now = g / F
        if now >= b:
            break
        if g != last and g % F == 0 and now >= a:
            rows.append(np.frombuffer(bytes(emu.mem.read(LO, HI, 1, False)), dtype="<i2").copy())
        last = g
        held = [k for s, d, k in keys if s <= now < s + d]
        pos = [(x0 + (x1 - x0) * min((now - s) / max(d - 1, 1), 1), y0 + (y1 - y0) * min((now - s) / max(d - 1, 1), 1))
               for s, d, x0, y0, x1, y1 in touch if s <= now < s + d]
        if pos:
            emu.e.input.touch_set_pos(round(pos[0][0]), round(pos[0][1]))
        else:
            emu.e.input.touch_release()
        emu.step(held)
    emu.screenshot(out[:-4] + ".ppm")
    np.save(out, np.array(rows))


def compare(scene, F):
    a, b = (np.load(f"out/rates_{scene}_{f}.npy") for f in (1, F))
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    keep = np.nonzero((a != a[0]).any(0) & (b != b[0]).any(0))[0]
    a, b = a[:, keep].astype(np.int64), b[:, keep].astype(np.int64)
    da, db = np.diff(a, axis=0), np.diff(b, axis=0)
    ma, mb = np.median(np.abs(da), 0), np.median(np.abs(db), 0)     # typical change per step: ignores wraps
    steady = ((da != 0).mean(0) > .5) & ((db != 0).mean(0) > .5) & (ma < 0x2000) & (mb < 0x4000)
    r = mb / np.maximum(ma, 1e-9)
    print(f"== {scene}: {n} steps, {steady.sum()} steady values")
    rows = []
    for i in np.nonzero(steady & ((r >= 1.5) | (r <= 1 / 1.5)))[0]:
        same = max((np.unique(np.abs(d[:, i]), return_counts=True)[1].max() / len(d)) for d in (da, db))
        rows.append((-same, LO + 2 * int(keep[i]), r[i], ma[i], mb[i], a[:4, i].tolist(), b[:4, i].tolist()))
    groups = {}                         # copies of one counter (step stamps of textures, sounds) count once
    for s, ad, q, x, y, u, v in sorted(rows):
        groups.setdefault((x, y, tuple(u)), []).append((s, ad, q, x, y, u, v))
    for g in list(groups.values())[:int(os.environ.get("TOP", 30))]:
        s, ad, q, x, y, u, v = g[0]
        print(f"  {ad:08X} x{q:<5.2f} {x:g} -> {y:g}  constant {-s:.0%}  {u} | {v}" + (f"  (+{len(g)-1} like it)" if g[1:] else ""))


def main():
    if sys.argv[1] == "--run":
        record(sys.argv[2], int(sys.argv[3]), sys.argv[4])
        os._exit(0)
    F, names = int(sys.argv[1]), sys.argv[2:] or list(SCENES)
    jobs = [(s, f) for s in names for f in (1, F) if f > 1 or not os.path.exists(f"out/rates_{s}_1.npy")]

    def child(j):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--run", j[0], str(j[1]),
                            f"out/rates_{j[0]}_{j[1]}.npy"], capture_output=True, text=True, timeout=100)
        if r.returncode:
            print(j, r.stderr[-400:])
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(child, jobs))
    for s in names:
        compare(s, F)


main()
