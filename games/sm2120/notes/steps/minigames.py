"""Opens a touch minigame (1-28) from any state of play, original game: python minigames.py ch08 1 2 3 -> out/sm2120/st/mgNN.mln
Calls the game's own function (0201348C: object of the game modes, number) once from the main loop."""
from lib import *
from asm import assemble
STUB, MODES = 0x023E2000, 0x021F1EDC
def bl(a, t): return 0xEB000000 | (t - a - 8 >> 2) & 0xFFFFFF
st = sys.argv[1]
for n in map(int, sys.argv[2:]):
    m = machine(st, False); m.f(n=5); was = m.r(END)
    for a, w in assemble(STUB, f"push {{r0-r3, r12, lr}}\nldr r0, ={MODES:#x}\nmov r1, #{n}\nldr r12, =0x0201348C\nblx r12\npop {{r0-r3, r12, lr}}\nldr pc, =0x02017590\n.ltorg"):
        m.w(a, w)
    done = []
    cc = CALLBACK(lambda pc, r: done.append(1)); L.wm_cb(C.cast(cc, P)); exec_on(STUB)
    m.w(END, bl(END, STUB)); i = 0
    while not done and i < 30: m.f(); i += 1
    m.w(END, was); hooks_off(); m.f(n=200)
    m.save(f"{ROOT}/out/sm2120/st/mg{n:02d}.mln"); m.shot(f"{ROOT}/out/sm2120/mg{n:02d}.png")
    print(n, "mode", m.r(0x215B438), "calls", len(done), flush=True)
