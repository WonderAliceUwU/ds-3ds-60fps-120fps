"""Inside the levels: puts Spider-Man further in, lets him land, and plays a few seconds there in the original and with the codes.

    JOBS=3 python games/ssd120/notes/inside.py 1-91

From the state of the entrance (maps.py) his position is written: 100 to 900 units to the right, else to the left, and 0 or
40 up. A place counts if he then stands still on something for 10 steps, in front of the camera, which stops at the edges of the level. The two furthest of each map are played: 4 s, same buttons."""
import os
import sys
import tempfile
from multiprocessing import get_context

from play_stats import CHARACTER, COUNTER, ROOT, name, play
from wm import M, events, exec_on, hooks_off

s32 = lambda v: v - (1 << 32) if v >> 31 else v
CODES = ROOT + "/games/ssd120/codes.txt"


def people(m):
    hooks_off()
    exec_on(CHARACTER)
    m.f(0, n=8)
    r = {int(e["r0"]): name(m, m.r(int(e["r0"]))) for e in events()}
    hooks_off()
    return r


def place(m, h):
    return s32(m.r(h + 0x5C)) / 4096, s32(m.r(h + 0x60)) / 4096


def steps(m, n, k=0):
    c, t = m.r(COUNTER), m.t
    while m.r(COUNTER) - c < n and m.t - t < n / 10 + 1:
        m.f(k)
    return m.r(COUNTER) - c >= n


def seen(m, x):
    """The camera stops at the edges of the level: is he in front of it?"""
    return abs(s32(m.r(m.r(0x02162E38) + 0xC)) / 4096 - x) < 28


def one(where):
    state, good = f"{ROOT}/out/ssd120/st/L{where:02d}_1.mln", []
    for d in (100, 200, 300, 450, 600, 900, -100, -200, -300, -450, -600, -900):
        for up in (0, 40):
            m = M("ssd120", refresh=1, arm9=4, state=state)
            h = [a for a, n in people(m).items() if n == "Spidey"]
            if not h:
                return where, "nobody", []
            x, y = place(m, h[0])
            m.w(h[0] + 0x5C, int((x + d) * 4096) & 0xFFFFFFFF)
            m.w(h[0] + 0x60, int((y + up) * 4096) & 0xFFFFFFFF)
            if not steps(m, 45):
                continue
            a = place(m, h[0])
            if steps(m, 10) and place(m, h[0]) == a and abs(a[0] - x) > 60 and abs(a[1] - y) < 400 and seen(m, a[0]):
                good.append((abs(a[0] - x), d, a, m))
                break
    good = sorted(good, key=lambda g: -g[0])[:2]
    out = []
    for _, d, a, m in good:
        with tempfile.TemporaryDirectory() as tmp:
            f = tmp + "/s.mln"
            m.save(f)
            m.shot(f"{ROOT}/out/ssd120/I{where:02d}_{d}.png")
            r = []
            for p in (0, 1):
                q = M("ssd120", refresh=1 + p, arm9=4, state=f, codes=CODES if p else None)
                keys, c, t, n, old = play(5, 200), q.r(COUNTER), q.t, 0, None
                while q.t - t < 4:
                    q.f(keys[min(199, int((q.t - t) * 30))])
                    new = q.screens()[0].tobytes()
                    n, old = n + (new != old), new
                r.append(f"{(q.r(COUNTER) - c) / 4:.1f} steps/s {n / 4:.0f} pictures/s")
            who = sorted(n for n in people(q).values() if n != "Spidey")
        out.append((d, f"{a[0]:.0f},{a[1]:.0f}", " | ".join(r), " ".join(who)))
    return where, "", out


if __name__ == "__main__":
    a, b = (sys.argv[1] + "-" + sys.argv[1]).split("-")[:2]
    with get_context("spawn").Pool(int(os.environ.get("JOBS", 6))) as pool:
        for w, what, r in pool.imap(one, range(int(a), int(b) + 1)):
            print(w, what or ("no place further in" if not r else ""), flush=True)
            for x in r:
                print("    ", *x, flush=True)
