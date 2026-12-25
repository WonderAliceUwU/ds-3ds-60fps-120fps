"""Physics of Spider-Man, original | codes: the same buttons by step of the game, position at every step.

    python games/ssd120/notes/physics.py a1,L46

Each action from the state itself: distance after it, highest point, steps in the air, largest gap between the two paths (units of the game)."""
import multiprocessing as mp
import sys

from play_stats import COUNTER, ROOT, name, signed
from wm import M, events, exec_on, hooks_off, keys

ACTIONS = {"walk right": "RIGHT*30 _*20", "walk left": "LEFT*30 _*20", "turn": "RIGHT*12 LEFT*20 _*18", "jump": "B*2 _*48", "long jump": "B*12 _*38",
           "running jump": "RIGHT*10 RIGHT+B*8 RIGHT*22 _*10", "double press": "B*3 _*6 B*3 _*38", "swing": "RIGHT+B*6 RIGHT*4 RIGHT+R*25 RIGHT*15",
           "zip": "B*4 _*4 A*3 _*39", "combo": "Y*2 _*5 Y*2 _*5 Y*2 _*5 Y*2 _*27", "strong hit": "X*2 _*48", "air hit": "B*4 _*4 Y*2 _*40"}


def run(state, codes):
    m = M("ssd120", refresh=2 if codes else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln", codes=ROOT + "/games/ssd120/codes.txt" if codes else None)
    m.f(0, n=40 if codes else 20)
    hooks_off()
    exec_on(0x01FFA79C)
    hero = None
    for _ in range(8):
        m.f(0)
        for e in events():
            if name(m, m.r(int(e["r0"]))) == "Spidey":
                hero = int(e["r0"])
    hooks_off()
    out = {}
    for what, text in ACTIONS.items():
        plan = [keys(p.split("*")[0]) if p[0] != "_" else 0 for p in text.split() for _ in range(int(p.split("*")[1]))]
        plan += [0] * 25
        m.load(ROOT + f"/out/ssd120/st/{state}.mln")
        m.f(0, n=40 if codes else 20)
        while m.r(COUNTER) == (c := m.r(COUNTER)):  # from the start of a step
            m.f(0)
            if m.r(COUNTER) != c:
                break
        c, path, guard = m.r(COUNTER), {}, 0
        while (i := m.r(COUNTER) - c) < len(plan) and guard < 900:
            path.setdefault(i, (signed(m.r(hero + 0x5C)) / 4096, signed(m.r(hero + 0x60)) / 4096))
            m.f(plan[i])
            guard += 1
        out[what] = [path[i] for i in sorted(path)]
    return out


def one(a):
    return a, run(*a)


if __name__ == "__main__":
    states = sys.argv[1].split(",")
    with mp.get_context("spawn").Pool(2) as pool:
        r = dict(pool.map(one, [(s, c) for s in states for c in (False, True)]))
    for s in states:
        for what in ACTIONS:
            A, B = r[s, False][what], r[s, True][what]
            f = lambda p: (p[-1][0] - p[0][0], max(y for _, y in p) - p[0][1], sum(abs(y - p[0][1]) > .05 for _, y in p))
            a, b = f(A), f(B)
            gap = max(abs((p[0] - A[0][0]) - (q[0] - B[0][0])) + abs((p[1] - A[0][1]) - (q[1] - B[0][1])) for p, q in zip(A, B))
            print(f"{s:4s} {what:13s} way {a[0]:6.2f} | {b[0]:6.2f}   height {a[1]:5.2f} | {b[1]:5.2f}   steps up {a[2]:3d} | {b[2]:3d}   gap {gap:.2f}")
