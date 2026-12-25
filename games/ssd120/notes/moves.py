"""Fixed moves, original | codes: way in x and y after each, and the states with the way done in them, step by step the same buttons.

    python games/ssd120/notes/moves.py L28_1"""
import multiprocessing as mp
import sys

from play_stats import CHARACTER, COUNTER, ROOT, name, signed
from wm import M, events, exec_on, hooks_off, keys

MOVES = {"run 12, hit": "RIGHT*12 Y*2", "run 20, hit": "RIGHT*20 Y*2", "run 20, hit on the run": "RIGHT*20 RIGHT+Y*2 RIGHT*10",
         "run 20, 3 hits": "RIGHT*20 Y*2 _*4 Y*2 _*4 Y*2", "turn and hit": "RIGHT*12 LEFT*3 LEFT+Y*2", "long hits": "RIGHT*12 X*2 _*8 X*2",
         "hit up": "RIGHT*12 UP+Y*2", "hit down": "RIGHT*12 DOWN+Y*2", "jump, hit": "RIGHT*12 RIGHT+B*6 Y*2", "jump, 2 hits": "RIGHT*12 RIGHT+B*6 Y*2 _*5 Y*2",
         "jump, hit down": "RIGHT*12 RIGHT+B*6 DOWN+Y*2", "jump, late hit": "RIGHT*12 B*3 _*11 Y*2", "web": "RIGHT*12 A*2", "web in the air": "B*6 A*2",
         "grapple": "RIGHT*12 L*4", "grapple up": "UP+L*4", "zip and hit": "R*4 _*8 Y*2", "swing": "RIGHT*12 B*4 _*3 R*12", "swing, hit": "RIGHT*12 B*4 _*3 R*12 Y*2",
         "wall": "LEFT*50 LEFT+B*4 LEFT*20", "wall, jump off": "LEFT*50 LEFT+B*4 LEFT*12 B*3 RIGHT*6", "double jump": "RIGHT*8 B*3 _*6 B*3", "dodge": "L+RIGHT*4"}


def run(a):
    state, what, patch = a
    k = []
    for item in MOVES[what].split():
        b, _, n = item.partition("*")
        k += [keys(b) if b != "_" else 0] * int(n)
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln", codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    m.f(0, n=80 if patch else 40)
    hooks_off()
    exec_on(CHARACTER)
    first, hero, seen, last = m.r(COUNTER), None, [], -1
    while (i := m.r(COUNTER) - first) < len(k) + 60:
        m.f(k[i - 5] if 5 <= i < len(k) + 5 else 0)
        for e in events():
            if hero is None and name(m, m.r(int(e["r0"]))) == "Spidey":
                hero = int(e["r0"])
        if hero:
            f = m.r(hero + 0x13C)
            seen.append((signed(m.r(hero + 0x5C)) / 4096, signed(m.r(hero + 0x60)) / 4096, name(m, m.r(f + 0xF4)).replace("Hero", "")))
    way, order = {}, []
    for (x, y, _), (u, v, s) in zip(seen, seen[1:]):
        if s not in way:
            way[s] = 0
            order.append(s)
        way[s] += abs(u - x) + abs(v - y)
    return seen[-1][0] - seen[0][0], seen[-1][1] - seen[0][1], max(s[1] for s in seen) - seen[0][1], ", ".join(f"{s} {way[s]:.1f}" for s in order)


if __name__ == "__main__":
    for st in sys.argv[1].split(","):
        jobs = [(st, w, p) for w in MOVES for p in (0, 1)]
        with mp.get_context("spawn").Pool(4) as pool:
            out = pool.map(run, jobs, chunksize=1)
        for i, w in enumerate(MOVES):
            a, b = out[2 * i:2 * i + 2]
            print(f"{st} {w:24s} x {a[0]:7.2f} | {b[0]:7.2f}   y {a[1]:6.2f} | {b[1]:6.2f}   top {a[2]:6.2f} | {b[2]:6.2f}   {a[3]}  |  {b[3]}")
