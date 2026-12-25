"""Nobody touches a button: does every character walk the same path with the codes as in the original, step by step?

    python games/ssd120/notes/still.py L80,L72 600
    python games/ssd120/notes/still.py L80,L72 600 7        the original against itself with 7 random numbers less: how much is luck?

Per character: distance walked, the largest gap between the two paths at the same step, and when it first passes 4 units."""
import multiprocessing as mp
import sys

from play_stats import CHARACTER, COUNTER, ROOT, name, signed
from wm import M, events, exec_on, hooks_off


def run(a):
    state, steps, patch, skip = a
    m = M("ssd120", refresh=2 if patch else 1, arm9=4, state=ROOT + f"/out/ssd120/st/{state}.mln",
          codes=ROOT + "/games/ssd120/codes.txt" if patch else None)
    if skip:  # Mersenne twister: numbers left, the next one
        m.w(0x0215E084, m.r(0x0215E084) - skip)
        m.w(0x0215E088, m.r(0x0215E088) + 4 * skip)
    hooks_off()
    exec_on(CHARACTER)
    first, last, seen, way, names = m.r(COUNTER), -1, {}, {}, {}
    for _ in range(steps * 12):
        i = m.r(COUNTER) - first
        if i >= steps:
            break
        if i != last:
            last = i
            for im, at in seen.items():
                if at >= i - 1:
                    actor = m.r(im)
                    names.setdefault(im, name(m, actor))
                    way.setdefault(im, {})[i] = (signed(m.r(im + 0x5C)) / 4096, signed(m.r(im + 0x60)) / 4096, m.r(m.r(im + 0x13C) + 0x14C) & 0xFFFF)
        m.f(0)
        for e in events():
            seen[int(e["r0"])] = m.r(COUNTER) - first
    return state, names, way


if __name__ == "__main__":
    steps = int(sys.argv[2])
    luck = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    jobs = [(s, steps, p and not luck, p * luck) for s in sys.argv[1].split(",") for p in (0, 1)]
    with mp.get_context("spawn").Pool(2) as pool:
        out = pool.map(run, jobs, chunksize=1)
    for (s, names, a), (_, _, b) in zip(out[::2], out[1::2]):
        for im in a:
            if im not in b:
                print(s, names[im], "not there with the codes")
                continue
            both = sorted(set(a[im]) & set(b[im]))
            walk = [sum(abs(w[j][q] - w[i][q]) for i, j in zip(both, both[1:]) for q in (0, 1)) for w in (a[im], b[im])]
            gap = {i: abs(a[im][i][0] - b[im][i][0]) + abs(a[im][i][1] - b[im][i][1]) for i in both}
            off = [i for i in both if gap[i] > 4]
            print(f"{s} {names[im]:16s} walked {walk[0]:7.1f} | {walk[1]:7.1f}  largest gap {max(gap.values()):6.1f}  over 4 from step {off[0] if off else '-'}")
