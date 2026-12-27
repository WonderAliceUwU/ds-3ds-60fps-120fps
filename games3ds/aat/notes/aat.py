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

    CELLS = 0x555FF8  # last 8 bytes of .bss: scenario, message
    SCRIPT, GAME = 0x3B1F8C, 0x2B45C0  # script (+0xC pointer, +0x4A message); which of the three games (0-2)

    def jump(self, scenario, message=0x80, fresh=False):
        """Right after load("out/aat/episel<GAME>.st"): confirm the first episode, but start `scenario` at `message` (0x80 = its first one;
        1-0x7F = that many 128ths of the way through the messages it has).
        0x1F5208 reads the scenario of the chosen episode (work +0x89), 0x158574 (trials) and 0x15AC88 (investigations) ask for the first
        message. They read cells, so that one process can make many jumps (compiled code does not change)."""
        import asm
        code = [(0x21CF6C, f"ldr r0, ={self.CELLS:#x}\nldrb r0, [r0]\nstrb r0, [r4, #0x89]\nb 0x1f520c"), (0x1F5208, "b 0x21cf6c")]
        # here the script of the scenario is loaded: below 0x80 the cell is a part (128ths) of its messages. Only r0, r2 and r3 are free
        code += [(0x21CF8C, f"ldr r2, ={self.CELLS:#x}\nldrh r0, [r2, #4]\ncmp r0, #0x80\nbxhs lr\nldr r3, =0x3f9250\nldrh r3, [r3]\n"
                            "mul r0, r3, r0\nlsr r0, r0, #7\nadd r0, r0, #0x80\nbx lr"), (0x158574, "bl 0x21cf8c"), (0x15AC88, "bl 0x21cf8c")]
        for at, src in code:  # constructors nothing calls (deadcode.py)
            for a, w in asm.assemble(at, src):
                self.write(a, w)
        self.write(self.CELLS, scenario)
        self.write(self.CELLS + 4, message)
        if fresh:  # this code has run already since power on: a state makes the emulator compile it again
            self.save_state(f"{self.dir}/jump.st")
            self.load_state(f"{self.dir}/jump.st")
        self.go(5)
        self.touch = (280, 230)
        self.go(6)
        self.touch = None

    def message(self):
        return self.read(self.SCRIPT + 0x4A, "u16")

    def bot(self, every=15, bits=1):
        """A press (bits: 1 = A) every so many steps, put in by the game's own step number right after it has read the buttons (0x10173C), so that
        the original and the patch get it in the very same step. Pressed from the emulator, a step that comes a refresh late gets it in another."""
        import asm
        stub = 0x21CF6C + 0x60
        src = f"""push {{r4, lr}}
bl 0x102074
ldr r0, ={self.WORK:#x}
ldr r0, [r0]
bic r0, r0, #0xff0000
b1: subs r0, r0, #{every}
bpl b1
adds r0, r0, #{every}
ldr r1, =0x477250
ldr r2, [r1]
cmp r0, #3
orrlo r2, r2, #{bits}
str r2, [r1]
cmp r0, #0
moveq r2, #{bits}
streq r2, [r1, #8]
streq r2, [r1, #0xc]
pop {{r4, pc}}"""
        for a, w in asm.assemble(stub, src) + asm.assemble(0x10173C, f"bl {stub:#x}"):
            self.write(a, w)
