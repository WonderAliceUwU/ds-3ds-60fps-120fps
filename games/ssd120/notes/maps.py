"""Opens any map of the game (MapID 1-91) from a state in play, and says who is in it.

    python games/ssd120/notes/maps.py orig 38-69 0,2,3          original, spawn points 0, 2 and 3
    python games/ssd120/notes/maps.py codes 1-91 1              the change of map itself runs with the codes on

Calls 0x020CF434(InGame, &MapID, spawn point) once, from a routine in the free end of ITCM put in place of the call at 0x020CF32E
(r4 = InGame there). States go to out/ssd120/st/<L or C><map>_<spawn>.mln, pictures beside them."""
import multiprocessing as mp
import os
import sys

from play_stats import CHARACTER, COUNTER, ROOT, name, play
from wm import M, events, exec_on, hooks_off

SITE, GOTO, STUB = 0x020CF32E, 0x020CF434, 0x01FFFF00
OUT = ROOT + "/out/ssd120/st/"
CODES = ROOT + "/games/ssd120/codes.txt"


def bl(at, to):
    d = to - at - 4
    return 0xF000 | d >> 12 & 0x7FF, 0xF800 | d >> 1 & 0x7FF


def put(m, a, halves):
    for i, h in enumerate(halves):
        w = m.r(a + 2 * i & ~3)
        m.w(a + 2 * i & ~3, w & 0xFFFF0000 | h if not a + 2 * i & 2 else w & 0xFFFF | h << 16)


def goto(m, where, spawn=1):
    """With the codes off."""
    old = [m.rh(SITE), m.rh(SITE + 2)]
    code = [0xB510, 0x1C20, 0xA103, 0x4A04, *bl(STUB + 8, GOTO), 0xBD10, 0x46C0, 0, 0]  # push; r0 = r4; r1 = &id; r2 = spawn; bl; pop
    code += [where, 0, spawn, 0]
    at = STUB - 0x01FF8000
    for i, h in enumerate(code):
        m.itcm[at + 2 * i], m.itcm[at + 2 * i + 1] = h & 255, h >> 8
    put(m, SITE, bl(SITE, STUB))
    hooks_off()
    exec_on(STUB)
    for _ in range(20):
        m.f(0)
        if len(events()):
            break
    else:
        raise RuntimeError("not in play")
    put(m, SITE, old)
    hooks_off()


def who(m):
    hooks_off()
    exec_on(0x020CF300, CHARACTER)
    m.f(0, n=12)
    here, seen = None, {}
    for e in events():
        if int(e["pc"]) & ~1 == CHARACTER:
            seen[int(e["r0"])] = name(m, m.r(int(e["r0"])))
        else:
            g = m.r(int(e["r0"]) + 8)
            p = m.r(g + 0x78)
            here = m.r(m.r(p - 4 + 0xC) + 0x158) if p else None
    hooks_off()
    return here, " ".join(sorted(seen.values()))


def one(a):
    codes, where, spawn = a
    try:
        m = M("ssd120", refresh=1 + codes, arm9=4, state=OUT + "a1.mln")
        # the codes are not on yet: the display is kept at 60 Hz until they are
        m.cfg = (1, 4)
        m.f(0, n=4)
        goto(m, where, spawn)
        m.cfg = (1 + codes, 4)
        if codes:
            m.codes(CODES)
        c, t = m.r(COUNTER), m.t
        while m.t < t + (3 if codes else 7):
            m.f(0)
        n, old, k, t2 = 0, None, play(4, 240), m.t
        while codes and m.t < t2 + 5:  # random play: pictures a second
            m.f(k[int((m.t - t2) * 30)])
            new = m.screens()[0].tobytes()
            n, old = n + (new != old), new
        c = (m.r(COUNTER) - c) / (m.t - t)
        here, them = who(m)
        pics = n / 5
        n = f"{'C' if codes else 'L'}{where:02d}_{spawn}"
        m.shot(OUT + n + ".png")
        if not codes:
            m.save(OUT + n + ".mln")
        return where, spawn, here, f"{c:.1f} steps/s", f"{pics:.0f} pictures/s", them
    except Exception as e:
        return where, spawn, repr(e)


if __name__ == "__main__":
    a, b = (sys.argv[2] + "-" + sys.argv[2]).split("-")[:2]
    jobs = [(sys.argv[1] == "codes", i, int(s)) for i in range(int(a), int(b) + 1) for s in sys.argv[3].split(",")]
    with mp.get_context("spawn").Pool(int(os.environ.get("JOBS", 6))) as pool:
        for r in pool.imap(one, jobs):
            print(*r, flush=True)
