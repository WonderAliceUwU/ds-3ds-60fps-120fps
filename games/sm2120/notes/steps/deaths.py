"""deaths.py SECONDS FIRST_SEED LAST_SEED state...: random play without START until the hero dies (game mode 12), original against the codes.
Per run: second of the death (- if alive), health lost before it, health at the end, and the hero's height at the end (a fall has health left)."""
from lib import *
MODE, HEALTH = 0x0215B438, 0x0215B3EC
s = lambda v: v - (1 << 32) if v >> 31 else v
def run(st, new, seq):
    m = machine(st, new); k = 2 if new else 1; H = [0]
    cb = CALLBACK(lambda pc, r: H.__setitem__(0, r[0])); L.wm_cb(C.cast(cb, P)); exec_on(HERO)
    old, lost, ago, y = s(m.r(HEALTH)), 0, 0, 0
    for i, key in enumerate(seq):
        for _ in range(k): m.f(*key)
        h, g = s(m.r(HEALTH)), m.r(MODE)
        if h < old: lost += old - h
        old = h
        if g == 14 and H[0]: y = s(m.r(H[0] + 0x29C))
        if g in (12, 17, 1): hooks_off(); return round(i / 60, 1), lost, h, y, g
    hooks_off(); return None, lost, old, y, g
if __name__ == "__main__":
    secs, a, b = map(int, sys.argv[1:4]); T = np.zeros((2, 3))
    for st in sys.argv[4:]:
        for seed in range(a, b + 1):
            seq = [((0 if q[0] & wm.KEY["START"] else q[0]),) + tuple(q[1:]) for q in chance(seed, secs * 60)]
            r = [run(st, n, seq) for n in (False, True)]
            for n in (0, 1): T[n] += [r[n][0] is not None, r[n][1], r[n][0] or secs]
            if r[0][0] is not None or r[1][0] is not None: print(st, seed, *r, flush=True)
    for n in (0, 1): print("codes   " if n else "original", f"deaths {T[n,0]:.0f}, health lost {T[n,1]:.0f}, seconds alive {T[n,2]:.0f}: {T[n,1]/T[n,2]:.2f} health/s", flush=True)
