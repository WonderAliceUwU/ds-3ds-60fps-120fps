"""Do the ends of the web lines move every step? (DeSmuME, original / 60 / 120, savestates of games/sm3)

    .venv/bin/python games/sm3120/notes/weblines.py [test ...]

First: games/sm3/notes/build_codes.py 2 --bench and 4 --bench. For each line (object, kind: +0x22C) and each
end (A = hand, B = far end) prints the mean change of speed from one step to the next, in units per original step
squared: about the same in the three versions if the end moves evenly, tens of times more if it moves in steps of 30 a
second while the hero moves every step."""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
os.chdir(ROOT)
G, DRAW = 0x02133CB8, 0x02089304


def lines(name, F):
    import test as T
    path = f"out/sm3bench{max(F, 2)}/tests/{name}.json"
    spec = json.load(open(path))
    emu = T.Emu(json.load(open("games/sm3/game.json"))["rom"])
    out = {}

    def draw(e):
        o = e.regs()["r0"]
        s32 = [(e.read(o + k) ^ 0x80000000) - 0x80000000 for k in (0x1E4, 0x1E8, 0x1FC, 0x200)]
        out.setdefault(e.read(o + 0x22C), {})[e.read(G)] = s32     # the last call of a step is the one drawn
    emu.on_exec(DRAW, draw)
    T.one_run(emu, spec, T.game_dir_of(path), T.read_codes(f"out/sm3bench{F}/codes.txt") if F > 1 else [],
              "patch" if F > 1 else "original")
    res = {}
    for kind, d in out.items():
        g = sorted(d)
        runs = [(d[a], d[a + 1], d[a + 2]) for a in g if a + 1 in d and a + 2 in d]
        if len(runs) >= 3 * F and kind < 16:
            res[kind] = [len(g)] + [round(sum(abs(p[i] - 2 * q[i] + r[i]) for p, q, r in runs for i in ends)
                                          * F * F / len(runs) / 2) for ends in ((0, 1), (2, 3))]
    return res


if __name__ == "__main__":
    if sys.argv[1:2] == ["-one"]:
        print("RESULT", json.dumps(lines(sys.argv[2], int(sys.argv[3]))))
        sys.stdout.flush()
        os._exit(0)
    print(f"{'test':<14}{'line':<6}{'steps':<16}{'A: orig / 60 / 120':<24}B: orig / 60 / 120")
    for name in sys.argv[1:] or ["swing_start", "swing_mid", "web_pull"]:
        ps = [subprocess.Popen([sys.executable, __file__, "-one", name, str(F)], stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, text=True) for F in (1, 2, 4)]
        r = [json.loads(next(x for x in p.communicate()[0].splitlines() if x.startswith("RESULT"))[7:]) for p in ps]
        for kind in sorted(set(r[0]) & set(r[1]) & set(r[2]), key=int):
            c = [" / ".join(str(v[kind][i]) for v in r) for i in range(3)]
            print(f"{name:<14}{kind:<6}{c[0]:<16}{c[1]:<24}{c[2]}")
