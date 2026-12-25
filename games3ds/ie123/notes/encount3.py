"""Random encounters of IE3 while walking: the first field gets encounters (map info 0x8800374: +0x5A0 on, +0x5A1 rate, +0x5BB0 rivals) and
the player walks to and fro. Counts the dice (0xA29BBC) with a low rate, or says when the battle starts with a rate > 0.

    encount3.py <field state with a team> <rate> <n60> [--patch] [--save st]      EMU3DS_VBLANK_MULT=1, or 2 with --patch"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hook import assemble  # noqa: E402
from hz120 import steps  # noqa: E402
from ie import make_emu, put_words  # noqa: E402

MAP, SITE, CAVE, N = 0x8800374, 0xA29BB8, 0x42E100, 0x42E0F0      # the dice's argument; cave and counter in unused memory

if __name__ == "__main__":
    a = sys.argv
    m, rate, n = int(os.environ["EMU3DS_VBLANK_MULT"]), int(a[2]), int(a[3])
    e = make_emu(a[1])
    if "--patch" in a:
        import even120
        put_words(e, even120.words("3"))
    for _ in range(30 * m):
        e.step(None)
    w = assemble(0x231200, f"push {{r1, r2}}\nldr r1, ={N:#x}\nldr r2, [r1]\nadd r2, r2, #1\nstr r2, [r1]\npop {{r1, r2}}\nmov r0, #100\nldr pc, ={SITE + 4:#x}\n.ltorg\n")
    w[SITE] = 0xEA000000 | (((0x231200 - SITE - 8) >> 2) & 0xFFFFFF)
    e.write(N, 0, 4)
    put_words(e, w)
    rows = [(0x65, 30), (0x66, 30), (0x69, 20), (0x6B, 20), (0, 0), (0, 0), (0, 0)]
    e.write(MAP + 0x5BB0, 5, 4)
    for q, (i, p) in enumerate(rows):
        e.write(MAP + 0x5BB4 + 4 * q, i | p << 16, 4)
    st = e.read(e.read(0x87EB4CC) + 0x2C)
    at, last = [], 0
    for f, (k, t) in enumerate(steps(",".join(["RIGHT*40,LEFT*40"] * (n // 80 + 1)))[:n]):
        for _ in range(m):
            e.write(MAP + 0x5A0, 3 | e.read(MAP + 0x5A0, "u8"), 1)
            e.write(MAP + 0x5A1, rate, 1)
            e.step(k)
        c = e.read(N)
        if c != last:
            at.append(f)
            last = c
        if e.host(st) and e.read(st + 0xC, "u8") == 0xB:
            print("battle at", f)
            break
    print("dice", last, "at", at, "timer", e.read(st + 0xE0, "s32") if e.host(st) else None)
    if "--save" in a:
        e.save_state(a[a.index("--save") + 1])
