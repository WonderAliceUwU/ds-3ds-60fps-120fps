"""Boss fights and later missions in WideMelon 120's core: the hero stands still and is hit by the original, the
60 and the 120 fps codes from the same moments. Needs a save with the story finished (any slot 1):

    HOST=<host binary> SAVE=<raw 512-byte save> .venv/bin/python games/sm3120/notes/bosses.py [stage ...]

The stage (0x02137134) and mission (0x02137140) are forced while the game loads the save, then released. Prints
the hits on the hero (stat 0x02136EA0), when they land, and the mission clock (0x02136FC0)."""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import host_scenes as S  # noqa: E402

OUT = os.path.join(S.OUT, "bosses")
HP, CLOCK = "02136EA0", "02136FC0"
# stage group, mission, seconds, keys during the fight (a tap that ends a dialogue)
STAGES = {"8-9": (8, 9, 12, ""), "9-1": (9, 1, 20, ""), "11-15": (11, 15, 17, ""), "16-3": (16, 3, 12, ""),
          "10-2": (10, 2, 13, "2:8000D0A6:0.2"), "12-6": (12, 6, 13, "2:8000D0A6:0.2")}
RUNS = {v: S.RUNS[v] for v in ("original", "60", "120")}
STARTS = 3


def start(name, k):
    """State k of a fight, made with the original game."""
    os.makedirs(OUT, exist_ok=True)
    menu, first, path = (os.path.join(OUT, n + ".mln") for n in ("menu", name, f"{name}_{k}"))
    if not os.path.exists(menu):
        run(["--secs", "31.8", "--save", os.path.abspath(os.environ["SAVE"]), "--keys", "30:8000D047:0.2",
             "--state-out", menu])
    if not os.path.exists(first):
        group, mission = STAGES[name][:2]
        codes = os.path.join(OUT, name + ".txt")
        with open(codes, "w") as f:
            f.write(f"02137134 {group:08X}\n02137138 00000000\n0213713C 00000000\n02137140 {mission:08X}\n")
        S.host(17.5, "0.3:80008047:0.2," + ",".join(S.tap(t, 208, 166, 0.2) for t in (11, 13, 15, 17)), menu, first,
               codes=codes)
    if not os.path.exists(path):
        S.host(0.05 + 0.23 * k, "0:0:0.1", first, path)
    return path


def run(args):
    import subprocess
    subprocess.run([S.HOST, S.ROM] + args, env=dict(os.environ, REFRESH="1", ARM9X="1"), capture_output=True, cwd=S.ROOT)


def fight(job):
    name, k, ver = job
    refresh, arm9x, codes = RUNS[ver]
    _, _, secs, keys = STAGES[name]
    w, stats = S.parse(S.host(secs, keys or "0:0:0.1", start(name, k), None, refresh, arm9x, codes, [HP, CLOCK, S.G]))
    hp = w[HP]
    hits = [(t, a - b) for (_, a), (t, b) in zip(hp, hp[1:]) if b < a]
    return job, hits, w[CLOCK][-1][1] - w[CLOCK][0][1], (w[S.G][-1][1] - w[S.G][0][1]) / secs, stats


def main():
    names = sys.argv[1:] or list(STAGES)
    for n in names:
        for k in range(STARTS):
            start(n, k)
    with ThreadPoolExecutor(4) as pool:
        res = {r[0]: r[1:] for r in pool.map(fight, [(n, k, v) for n in names for k in range(STARTS) for v in RUNS])}
    for n in names:
        for v in RUNS:
            q = [res[n, k, v] for k in range(STARTS)]
            print(f"{n:<6}{v:<9} hits {[len(r[0]) for r in q]} damage {[sum(d for _, d in r[0]) for r in q]} "
                  f"times of the first run {[round(t, 2) for t, _ in q[0][0]]} mission clock {[r[1] for r in q]} "
                  f"steps/s {min(r[2] for r in q):.0f} images/s {q[0][3][1]:.0f}")


if __name__ == "__main__":
    main()
