"""Bench library for the Ace Attorney Trilogy (3DS): one step() is always 1/60 s, whatever the display's rate.

    from aat import AAT
    g = AAT("tag"); g.load("out/aat/title.st"); g.go(300); g.shot("name")
"""
import os
import shutil
import sys

sys.path.insert(0, "games3ds/tools")
sys.path.insert(0, "tools")
from emu3ds import Emu3DS

ROM = "roms/Phoenix Wright Ace Attorney Trilogy.3ds"
TID = "0004000000138F00"
IPS = os.environ.get("AAT_IPS") or f"games3ds/aat/release/{TID}/exefs/code.ips"


class AAT(Emu3DS):
    """fps=120: the emulated display runs at 120 Hz, as with `refresh` = 2 on the Retroid, and a step is two of its VBlanks."""

    def __init__(self, tag, ips=None, fps=60, **kw):
        self.mult = 2 if int(fps) == 120 else 1
        self.each = None  # called after every VBlank
        self.tag = tag
        save = f"out/aat/save_{tag}/save"
        shutil.rmtree(f"{save}/Azahar/load/mods/{TID}", ignore_errors=True)
        if ips:
            os.makedirs(f"{save}/Azahar/load/mods/{TID}/exefs")
            shutil.copy(ips, f"{save}/Azahar/load/mods/{TID}/exefs/code.ips")
        super().__init__(ROM, savedir=save, **{"core": "rf", "vblank_mult": self.mult, **kw})
        self.dir = f"out/aat/{tag}"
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

    WORK = 0x3B1A28  # game work: +0 step counter, +8..+0xB main routine

    def places(self):
        return f"step {self.read(self.WORK)} work {self.read_bytes(self.WORK + 8, 24).hex(' ', 4)}"
