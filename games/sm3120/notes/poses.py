"""The poses of the baked models step by step (DeSmuME): are the whole ones the game's own, and does every step show
a new one? Compares the build with and without the call of caves/pose.s (site 0x0205B4AC).

    .venv/bin/python games/sm3120/notes/poses.py [test ...]      after build_codes.py 2 --bench and 4 --bench"""
import collections
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
import test as T  # noqa: E402


def child(name, F, blend):
    path = f"out/sm3bench{F}/tests/{name}.json"
    spec = json.load(open(path))
    spec["_path"] = path
    emu, out = T.Emu(json.load(open("games/sm3/game.json"))["rom"]), []

    def apply(e):
        r = e.regs()
        if r["r14"] == 0x0205B4B0:
            n, m = e.read(r["r0"] + 4), e.read(r["r0"] + 8) + e.read(r["r0"] + 12)
            out.append((r["r10"], e.read(0x02133CB8), hash(tuple(e.read(r["r2"] + 4 * i) for i in range(2 * n + 3 * m)))))
    emu.on_exec(0x020584E0, apply)
    codes = [c for c in T.read_codes(f"out/sm3bench{F}/codes.txt") if blend or not str(c).upper().startswith("0205B4AC")
             and tuple(c)[0] != 0x0205B4AC]
    T.one_run(emu, spec, T.game_dir_of(path), codes, "patch")
    print("\n" + json.dumps(out), flush=True)
    os._exit(0)


def main():
    if sys.argv[1:2] == ["--run"]:
        child(sys.argv[2], int(sys.argv[3]), sys.argv[4] == "1")
    names = sys.argv[1:] or ["run_right", "punch", "swing_start"]

    def run(job):
        r = subprocess.run([sys.executable, os.path.abspath(__file__), "--run", *map(str, job)], capture_output=True, text=True,
                           env=dict(os.environ, PYTHONHASHSEED="0"))
        layers = collections.defaultdict(dict)
        for layer, g, h in json.loads([x for x in r.stdout.splitlines() if x.startswith("[")][-1]):
            layers[layer][g] = h
        return layers
    jobs = [(n, F, b) for n in names for F in (2, 4) for b in (0, 1)]
    with ThreadPoolExecutor(4) as pool:
        res = dict(zip(jobs, pool.map(run, jobs)))
    for n in names:
        for F in (2, 4):
            for layer, old in res[n, F, 0].items():
                new, gs = res[n, F, 1][layer], sorted(old)
                ends = [g for g in gs if all(old.get(g - i) == old[g] for i in range(F))
                        and old.get(g + 1, old[g]) != old[g]]      # a step the game skips (hit stop) is not an end
                moved = [sum(p.get(g) != p.get(g - 1) for g in gs[1:]) for p in (old, new)]
                print(f"{n:<12} x{30 * F:<4} model {layer:08X}: whole poses {sum(new.get(g) == old[g] for g in ends)}/{len(ends)} "
                      f"identical at their last step; steps with a new pose {moved[0]} -> {moved[1]} of {len(gs) - 1}")


if __name__ == "__main__":
    main()
