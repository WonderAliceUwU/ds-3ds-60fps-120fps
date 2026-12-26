"""Bench library for Dual Destinies: run fast without drawing, call the game's functions, jump to any scene.

    from aa5 import AA5
    g = AA5("tag"); g.load("out/aa5/title.st"); g.jump(1, 100, 0); g.go(300); g.shot("name")

call(fn, r0..r3): a hook in sArea's vtable (data, so nothing already compiled is touched) runs a stub in the unused
tail of .text, which calls `fn` once, inside the game's own update.
"""
import os
import shutil
import struct
import sys

sys.path.insert(0, "games3ds/tools")
sys.path.insert(0, "tools")
import asm
from emu3ds import Emu3DS

asm.BIN = os.environ.get("ARM_NONE_EABI", asm.BIN)
ROM = "roms/Phoenix Wright Ace Attorney Dual Destinies.3ds"
TID = "00040000000F1400"
SMAIN, SAREA, SAVE = 0x57AE38, 0x57B4C0, 0x57B5F0
SAREA_VT = 0x54EC14
CAVE, BOX = 0x51B800, 0x51BF00


IPS = os.environ.get("AA5_IPS") or f"games3ds/aa5/release/{TID}/exefs/code.ips"


class AA5(Emu3DS):
    """One step() is always 1/60 s. fps=120: the emulated display runs at 120 Hz, as with `refresh` = 2 on the Retroid,
    and a step is two of its VBlanks. The core is the emulator of the Retroid (docs/3DS.md, "Shared bench")."""

    def __init__(self, tag, ips=None, fps=60, **kw):
        self.mult = 2 if int(float(fps)) == 120 else 1
        self.each = None  # called after every VBlank (every picture)
        kw = {"core": "rf", "vblank_mult": self.mult, **kw}
        self.tag = tag
        save = f"out/aa5/save_{tag}/save"
        shutil.rmtree(f"{save}/Azahar/load/mods/{TID}", ignore_errors=True)
        if ips:
            os.makedirs(f"{save}/Azahar/load/mods/{TID}/exefs")
            shutil.copy(ips, f"{save}/Azahar/load/mods/{TID}/exefs/code.ips")
        super().__init__(ROM, savedir=save, **kw)
        self.dir = f"out/aa5/{tag}"
        os.makedirs(self.dir, exist_ok=True)

    def step(self, keys=None):
        for _ in range(self.mult):
            super().step(keys)
            if self.each:
                self.each()

    def load(self, st, max=None):
        self.run(1)
        self.load_state(st)
        if max == 120 and os.path.exists(IPS):
            self.load_patch()  # before any frame runs: what the emulator has already compiled does not change
        self.draw(False)
        self.run(1)
        if max:
            self.write(self.read(SMAIN) + 0x30, float(max))

    def load_patch(self):
        """A state holds the original code: put the release IPS over it, so that it is what is tested."""
        d, i = open(IPS, "rb").read(), 5
        while d[i:i + 3] != b"EOF":
            o, n = int.from_bytes(d[i:i + 3], "big"), int.from_bytes(d[i + 3:i + 5], "big")
            self.write_bytes(0x100000 + o, d[i + 5:i + 5 + n])
            i += 5 + n

    def go(self, n, keys=None):
        self.run(n, keys)

    def drag(self, x0, y0, x1, y1, n, after=None):
        """Pen down at (x0, y0), n steps to (x1, y1), and up. after() runs once per step. The place changes every VBlank."""
        k = 0

        def move():
            nonlocal k
            k += 1
            t = min(1, k / (n * self.mult))
            self.touch = (round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t))
        self.touch, old, self.each = (x0, y0), self.each, move
        for _ in range(n):
            self.step()
            if after:
                after()
        self.touch, self.each = None, old

    def main(self, off, t="f32"):
        return self.read(self.read(SMAIN) + off, t)

    def shot(self, name, settle=4):
        self.draw(True)
        self.run(settle)
        self.draw(False)
        return self.screenshot(f"{self.dir}/{name}.png")

    def hook(self, slot):
        """Route vtable slot `slot` of sArea through the stub."""
        orig = self.read(SAREA_VT + 4 * slot)
        if CAVE <= orig < BOX:
            return
        src = f"""push {{r0-r7, lr}}
ldr r7, ={BOX}
ldr r6, [r7]
add r5, r7, #0x20
ldr r4, [r5]
add r4, r4, #1
str r4, [r5]
cmp r6, #0
beq done
mov r4, #0
str r4, [r7]
ldmib r7, {{r0-r3}}
blx r6
str r0, [r7, #0x14]
done:
pop {{r0-r7, lr}}
ldr pc, ={orig}
"""
        for a, w in asm.assemble(CAVE, src):
            self.write(a, w)
        for i in range(12):
            self.write(BOX + 4 * i, 0)
        self.write(SAREA_VT + 4 * slot, CAVE)

    LOG = 0x51BA00  # word 0 = number of entries, then (command, first parameter)

    def log_script(self):
        """Log every script command the game dispatches (0x233FD8: [r4+0x25C] = number, +0x260 = parameter). Only
        works while that code has not run yet in this process (nothing compiled): call it right after load()."""
        src = f"""push {{r0-r3}}
ldr r0, ={self.LOG}
ldr r1, [r0]
cmp r1, #100
bhs full
add r2, r0, r1, lsl #3
ldr r3, [r4, #0x25c]
str r3, [r2, #4]
ldr r3, [r4, #0x260]
str r3, [r2, #8]
add r1, r1, #1
str r1, [r0]
full:
pop {{r0-r3}}
ldr r1, [r4, #0x25c]
b 0x233FDC
"""
        for a, w in asm.assemble(self.LOG - 0x100, src):
            self.write(a, w)
        self.write(self.LOG, 0)
        for a, w in asm.assemble(0x233FD8, f"b {self.LOG - 0x100}"):
            self.write(a, w)

    def events(self):
        n = self.read(self.LOG)
        if not n:
            return []
        d = struct.unpack("<%dI" % (2 * n), self.read_bytes(self.LOG + 4, 8 * n))
        self.write(self.LOG, 0)
        return list(zip(d[::2], d[1::2]))

    def updates(self):
        """Game updates so far (counted by the sArea hook)."""
        return self.read(BOX + 0x20)

    def call(self, fn, *r, wait=30):
        self.hook(self.SLOT)
        for i, v in enumerate(r):
            self.write(BOX + 4 + 4 * i, v & 0xFFFFFFFF)
        self.write(BOX, fn)
        for _ in range(wait):
            self.step()
            if self.read(BOX) == 0:
                return self.read(BOX + 0x14)
        raise RuntimeError("call not taken")

    SLOT = 7  # once per update

    def types(self):
        """{class name: address of its type object (MtDTI)}: words in .bss that point to a class name."""
        out = {}
        d = self.read_bytes(0x57A000, 0x5D3000 - 0x57A000)
        code = open("out/aa5/code.bin", "rb").read()
        for i in range(0, len(d) - 32, 4):
            n, = struct.unpack_from("<I", d, i + 4)
            if 0x100000 <= n < 0x58B000 and code[n - 0x100000:n - 0xFFFFF] in (b"a", b"u", b"s", b"r", b"n", b"c", b"M"):
                s = code[n - 0x100000:n - 0x100000 + 48].split(b"\0")[0]
                if s.isalnum() and len(s) > 3:
                    out.setdefault(s.decode(), 0x57A000 + i)
        return out

    AREAS = dict(load=0x58AC94, extra=0x58D110, title=0x58ACF4, credit=0x58AC74, check=0x58AC54, logo=0x58ACB4,
                 mystery=0x58D370, purchase=0x58CF70, costume=0x58D0D0, boss=0x58D310)

    def area(self, name):
        """Open one of the game's screens (aScrnLoad, aScrnExtra, ...) with sArea's own jump (vtable slot 0x2C)."""
        a = self.read(0x57B4C0)
        self.call(self.read(self.read(a) + 0x2C), a, self.AREAS.get(name) or int(name, 16))

    def jump(self, scenario, chapter, scene):
        """The game's own jump: 0x4332C8 stores (scenario, chapter, scene) and asks sArea for aScenarioPreJump."""
        self.call(0x4332C8, 0, scenario, chapter, scene)
