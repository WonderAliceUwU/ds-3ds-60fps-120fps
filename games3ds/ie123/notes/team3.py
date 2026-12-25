"""Give the first field of IE3 a team, on the bench only: call the game's own "a player joins" (0xA98A98, what script command
0x9894E0 calls: manager 0x8805F54, team 0, player id, place, level, 0, 0) from a one-shot hook at the field update 0x97EEF4,
then put the four starters of a street match in 0x8806420. The original word goes back before the state is saved.

    team3.py <field state> <out state> <id,id,...> [level]"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hook import assemble  # noqa: E402
from ie import make_emu, put_words  # noqa: E402

SITE, CAVE, MGR, PARTY = 0x97EEF4, 0x231200, 0x8805F54, 0x8806420

if __name__ == "__main__":
    st, out, ids = sys.argv[1], sys.argv[2], [int(x, 0) for x in sys.argv[3].split(",")]
    level = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    src = "push {r0-r12, lr}\nldr r4, =0x42F7F0\nldr r5, [r4]\ncmp r5, #0\nbne done\nmov r5, #1\nstr r5, [r4]\n"
    for n, i in enumerate(ids):
        src += (f"mov r0, #{level}\nmov r1, #0\nmov r2, #0\nsub sp, sp, #16\nstm sp, {{r0, r1, r2}}\nldr r0, ={MGR:#x}\nmov r1, #0\n"
                f"ldr r2, ={i:#x}\nmov r3, #{n + 2}\nldr r12, =0xA98A98\nblx r12\nadd sp, sp, #16\n")
    src += f"done:\npop {{r0-r12, lr}}\npush {{r0, r1, r2, r4, r5, r6, r7, r8, sb, sl, fp, lr}}\nldr pc, ={SITE + 4:#x}\n"
    w = assemble(CAVE, src)
    w[SITE] = 0xEA000000 | (((CAVE - SITE - 8) >> 2) & 0xFFFFFF)
    e = make_emu(st)
    e.step(None)
    old = {a: e.read(a) for a in w}
    e.write(0x42F7F0, 0, 4)
    put_words(e, w)
    for _ in range(60):
        e.step(None)
    print("ran", e.read(0x42F7F0))
    put_words(e, old)
    first = e.read(PARTY) & 0xFFFF
    squad = ids + [first]                                   # the first one is the one on the pitch
    for base, row in ((PARTY, squad[:4]), (MGR + 0x40C, squad + [0] * (16 - len(squad)))):      # starters; squad by place
        for n, i in enumerate(row):
            e.write(base + 2 * n, i, 2)
    for n in range(4):                                      # place of each starter: 0 = the match leaves that one out (0xAB4528)
        e.write(PARTY + 10 + n, n + 1 if n < len(squad) else 0, 1)
    for _ in range(10):
        e.step(None)
    e.save_state(out)
    print("team", e.read_bytes(MGR + 0x40C, 32).hex(), "starters", e.read_bytes(PARTY, 8).hex())
