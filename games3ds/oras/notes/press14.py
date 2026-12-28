"""python press14.py <battle state> <orig|patch> <wait 0|1> : does the battle client see a press? One A press of 4 VBlanks after <wait>.
Prints, per VBlank, the parity, the key device's new-press word and the word LCLI keeps for the client's next even update."""
import sys
from turn14 import *
import patch60_14 as Q
st, m, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
emu = start(st, m); emu.draw(False)
g = emu.read(0x6F9DDC); d = emu.read(g + 0x14)
buf = lambda d: emu.read(d + (0x34 if not emu.read(d + 0x1C, "u8") else 0x44 if not emu.read(d + 0x1D, "u8") else 0x30))
for n in range(12):
    emu.step("A" if w <= n < w + 4 else None)
    print(m, w, n, "odd" if emu.read(Q.VBLANK) & 1 else "even", "new", hex(emu.read(buf(d) + 4)), "kept", hex(emu.read(Q.PADK)), flush=True)
os._exit(0)
