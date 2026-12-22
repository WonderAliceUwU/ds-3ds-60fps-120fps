"""Original / 60 / 120 in the same scenes with the same keys, by game time (DeSmuME, savestates of games/sm3).

    .venv/bin/python games/sm3120/notes/compare.py [test ...]

First: games/sm3/notes/build_codes.py 2 --bench and 4 --bench (they write out/sm3bench<F>/).
Each value is read once per original step (1/30 s; the patches run 2 or 4 game steps in it). The patches
answer a key or a touch a little sooner, so each curve is also compared after moving it by the constant
delay that fits best: `lead` = how many original steps sooner it runs, `err` = worst difference left, in %
of the range of the original curve. `peak` and `end` are the largest excursion and the last value."""
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import test as T  # noqa: E402

G = "02133CB8"


def curve(name, F):
    """{value: [[original step (fractions for the patches), value]..]} of one run."""
    path = f"out/sm3bench{max(F, 2)}/tests/{name}.json"
    spec = json.load(open(path))
    spec["_path"] = path
    if spec.get("axis") != "steps":       # wall_jump in games/sm3 has its keys in frames
        spec.update(axis="steps", inputs_in_steps=True, counter=G, factor=F)
        spec["inputs"] = [[a // 2, max(1, n // 2), k] for a, n, k in spec["inputs"]]
    emu = T.Emu(json.load(open("games/sm3/game.json"))["rom"])
    codes = T.read_codes(f"out/sm3bench{F}/codes.txt") if F > 1 else []
    trace, _ = T.one_run(emu, spec, T.game_dir_of(path), codes, "patch" if F > 1 else "original")
    g0, out = trace[0]["_G"], {}
    for row in trace:
        for k in spec["watch"]:
            out.setdefault(k, {})[(row["_G"] - g0) / F] = row[k]
    return {k: list(c.items()) for k, c in out.items()}


def child(job):
    """One emulator per process."""
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "--run", job[0], str(job[1])],
                       capture_output=True, text=True, timeout=300)
    line = [x for x in r.stdout.splitlines() if x.startswith("{")]
    if not line:
        raise SystemExit(f"{job}: {r.stderr[-800:]}")
    return job, {k: dict(map(tuple, c)) for k, c in json.loads(line[-1]).items()}


def fit(o, p, F):
    """(lead, worst difference, steps compared) with the best constant delay."""
    best = None
    for d in range(0, 3 * F + 1):
        pairs = [(o[k], p[k - d / F]) for k in o if k - d / F in p]
        if len(pairs) < 0.7 * len(o):
            continue
        err = max(abs(a - b) for a, b in pairs)
        if best is None or err < best[1]:
            best = (d / F, err, len(pairs))
    return best


def main():
    if sys.argv[1:2] == ["--run"]:
        print("\n" + json.dumps(curve(sys.argv[2], int(sys.argv[3]))), flush=True)
        os._exit(0)
    names = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob("out/sm3bench4/tests/*.json"))
    jobs = [(n, F) for n in names for F in (1, 2, 4)]
    with ThreadPoolExecutor(4) as pool:
        runs = dict(pool.map(child, jobs))
    print(f"{'test':<13}{'value':<8}{'peak orig':>10}{'60':>8}{'120':>8}  {'end orig':>9}{'60':>8}{'120':>8}"
          f"  {'lead 60':>8}{'120':>6}{'err 60':>8}{'120':>7}")
    for n in names:
        o = runs[n, 1]
        for v in o:
            base = o[v][min(o[v])]
            if max(o[v].values()) == min(o[v].values()):
                continue
            cols = [{k: x - base for k, x in runs[n, F][v].items()} for F in (1, 2, 4)]
            last = min(max(c) for c in cols)
            cols = [{k: x for k, x in c.items() if k <= last} for c in cols]
            rng = max(cols[0].values()) - min(cols[0].values())
            pk = [max(c.values(), key=abs) for c in cols]
            end = [c[max(c)] for c in cols]
            f = [fit(cols[0], cols[1], 2), fit(cols[0], cols[2], 4)]
            print(f"{n:<13}{v:<8}{pk[0]:>10}{pk[1]:>8}{pk[2]:>8}  {end[0]:>9}{end[1]:>8}{end[2]:>8}"
                  f"  {f[0][0]:>8.2f}{f[1][0]:>6.2f}{100*f[0][1]/rng:>7.1f}%{100*f[1][1]/rng:>6.1f}%")


if __name__ == "__main__":
    main()
