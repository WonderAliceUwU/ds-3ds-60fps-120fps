"""Bench library for Apollo Justice (3DS): one step() is always 1/60 s, whatever the display's rate.

    from aa4 import AA4
    g = AA4("tag"); g.load("out/aa4/title.st"); g.go(300); g.shot("name")
"""
import os
import shutil
import sys

sys.path.insert(0, "games3ds/tools")
sys.path.insert(0, "tools")
from emu3ds import Emu3DS

ROM = "roms/Apollo Justice Ace Attorney.3ds"
TID = "00040000001BD200"
IPS = os.environ.get("AA4_IPS") or f"games3ds/aa4/release/{TID}/exefs/code.ips"


class AA4(Emu3DS):
    """fps=120: the emulated display runs at 120 Hz, as with `refresh` = 2 on the Retroid, and a step is two of its VBlanks."""

    def __init__(self, tag, ips=None, fps=60, **kw):
        self.mult = 2 if int(fps) == 120 else 1
        self.each = None  # called after every VBlank
        self.tag = tag
        save = f"out/aa4/save_{tag}/save"
        shutil.rmtree(f"{save}/Azahar/load/mods/{TID}", ignore_errors=True)
        if ips:
            os.makedirs(f"{save}/Azahar/load/mods/{TID}/exefs")
            shutil.copy(ips, f"{save}/Azahar/load/mods/{TID}/exefs/code.ips")
        super().__init__(ROM, savedir=save, **{"core": "rf", "vblank_mult": self.mult, **kw})
        self.dir = f"out/aa4/{tag}"
        os.makedirs(self.dir, exist_ok=True)

    def step(self, keys=None):
        for _ in range(self.mult):
            super().step(keys)
            if self.each:
                self.each()

    def load(self, st, patch=False):
        self.run(1)
        self.load_state(st)
        if patch:
            self.load_patch()  # before any frame runs: what the emulator has already compiled does not change
        self.draw(False)

    def load_patch(self):
        d, i = open(IPS, "rb").read(), 5
        while d[i:i + 3] != b"EOF":
            o, n = int.from_bytes(d[i:i + 3], "big"), int.from_bytes(d[i + 3:i + 5], "big")
            self.write_bytes(0x100000 + o, d[i + 5:i + 5 + n])
            i += 5 + n

    def go(self, n, keys=None):
        self.run(n, keys)

    def shot(self, name, settle=6):
        self.draw(True)
        self.run(settle)
        self.draw(False)
        return self.screenshot(f"{self.dir}/{name}.png")

    CELLS = 0x535F80  # free end of .bss: scenario, message

    def jump(self, scenario, message=0x80):
        """Right after load("out/aa4/episel.st"): confirm the episode, but start `scenario` (0-19) at `message` (0x80 ... 0x7F + messages()).
        The scenario of the chosen episode is written at 0x203734, the first message is asked for at 0x179908 (trials) and 0x17B608
        (investigations). They read cells, so that one process can make many jumps (compiled code does not change)."""
        import asm
        for at, cell, ret in ((0x203734, 0, 0x20378C), (0x179908, 4, 0x17990C), (0x17B608, 4, 0x17B60C)):
            stub = 0x13E7A0 + 0x20 * (0, 0x179908, 0x17B608).index(at if at != 0x203734 else 0)
            for a, w in asm.assemble(stub, f"ldr r0, ={self.CELLS + cell:#x}\nldr r0, [r0]\nb {ret:#x}") + asm.assemble(at, f"b {stub:#x}"):
                self.write(a, w)
        self.write(self.CELLS, scenario)
        self.write(self.CELLS + 4, message)
        self.go(5)
        self.touch = (280, 230)
        self.go(6)
        self.touch = None

    def messages(self):
        """How many messages the script of this scenario has."""
        return self.read(0x3EADD8)
