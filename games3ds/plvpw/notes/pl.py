"""Bench library for Professor Layton vs. Phoenix Wright (3DS): one step() is always 1/60 s, whatever the display's rate.

    from pl import PL
    g = PL("tag"); g.load("out/pl/title.st"); g.go(300); g.shot("name")
"""
import os
import shutil
import sys

sys.path.insert(0, "games3ds/tools")
sys.path.insert(0, "tools")
from emu3ds import Emu3DS

ROM = "roms/plvpw.3ds"
TID = "0004000000100700"
IPS = os.environ.get("PL_IPS") or f"games3ds/plvpw/release/{TID}/exefs/code.ips"
ENV = 0x377028  # the game object: +0x910 / +0x914 refresh of this and the last picture, +0x918 base, +0x919 interval, +0x1514 time step


class PL(Emu3DS):
    """fps=120: the emulated display runs at 120 Hz, as with `refresh` = 2 on the Retroid, and a step is two of its VBlanks."""

    def __init__(self, tag, ips=None, fps=60, keep=False, **kw):
        self.mult = 2 if int(fps) == 120 else 1
        self.each = None  # called after every VBlank
        self.tag = tag
        save = f"out/pl/save_{tag}/save"
        shutil.rmtree(f"{save}/Azahar/load/mods/{TID}", ignore_errors=True)
        if ips:
            os.makedirs(f"{save}/Azahar/load/mods/{TID}/exefs")
            shutil.copy(ips, f"{save}/Azahar/load/mods/{TID}/exefs/code.ips")
        super().__init__(ROM, savedir=save, **{"core": "rf", "vblank_mult": self.mult, **kw})
        self.dir = f"out/pl/{tag}"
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

    def tap(self, x, y, n=6, after=20):
        self.touch = (x, y)
        self.go(n)
        self.touch = None
        self.go(after)

    def clock(self):
        """refresh of the picture, base, interval, time step"""
        return self.read(ENV + 0x910), self.read(ENV + 0x918, "u8"), self.read(ENV + 0x919, "u8"), self.read(ENV + 0x1514, "f32")


def sheet(files, dest, cols=5, w=300):
    """contact sheet of screenshots"""
    from PIL import Image
    ims = [Image.open(f) for f in files]
    h = w * 480 // 400
    s = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
    for k, im in enumerate(ims):
        s.paste(im.resize((w, h)), (k % cols * w, k // cols * h))
    s.save(dest)


class Bench:
    """Keys by the game's own step, and the game stopped at the end of a chosen step, so that the original and the patch can be compared:
        b = Bench(g); b.play(script, stops=[60, 120], at=callback)
    script(step) -> (buttons, stick, touch): a string or None, (x, y) in -1..1 or None, (x, y) in pixels or None.
    Three small hooks written over the game right after a state is loaded (they are not part of the patch)."""
    CODE, RING, N = 0x329E00, 0x3C7E00, 32  # ring of 12 bytes: buttons, stick x y, touch x y (0xFFFF = none)
    STEP, STOP, CALL = 0x3C7DF0, 0x3C7DF4, 0x3C7DD0
    LOG = 0x3C7D40  # changes of place: how many, then the last four: step, number, five arguments, who asked (lr)
    BITS = {"A": 1, "B": 2, "SELECT": 4, "START": 8, "RIGHT": 0x10, "LEFT": 0x20, "UP": 0x40, "DOWN": 0x80, "R": 0x100, "L": 0x200, "X": 0x400, "Y": 0x800}

    def __init__(self, g):
        import asm
        self.g = g
        src = f"""b buttons
b touch
b stop
b log
buttons: push {{r4, r5, r6, lr}}
mov r4, r1
bl 0x3089d0
ldr r5, ={self.STEP:#x}
ldr r0, [r5]
add r0, r0, #1
str r0, [r5]
bl ring
ldr r1, [r0]
str r1, [r4]
ldr r1, [r0, #4]
str r1, [r4, #12]
pop {{r4, r5, r6, pc}}
ring: ldr r1, ={self.STEP:#x}
ldr r1, [r1]
and r1, r1, #{self.N - 1}
add r1, r1, r1, lsl #1
ldr r0, ={self.RING:#x}
add r0, r0, r1, lsl #2
bx lr
touch: push {{r4, lr}}
mov r4, r1
bl ring
ldrh r1, [r0, #8]
ldrh r2, [r0, #10]
ldr r0, =0xffff
cmp r1, r0
moveq r1, #0
moveq r2, #0
strh r1, [r4]
strh r2, [r4, #2]
mov r0, #1
moveq r0, #0
strb r0, [r4, #4]
pop {{r4, pc}}
stop: push {{r4, lr}}
bl 0x2dc8ec
ldr r4, ={self.CALL:#x}
ldr r1, [r4]
cmp r1, #0
beq wait
mov r0, #0
str r0, [r4]
sub sp, sp, #16
add r3, r4, #12
ldm r3, {{r0, r2, r3, r12}}
stm sp, {{r0, r2, r3, r12}}
ldr r0, ={ENV:#x}
ldr r2, [r4, #4]
ldr r3, [r4, #8]
bl 0x25e630
add sp, sp, #16
str r0, [r4, #28]
wait: ldr r4, ={self.STEP:#x}
ldr r0, [r4]
ldr r1, [r4, #4]
cmp r0, r1
popne {{r4, pc}}
mov r0, #1
bl 0x26b870
b wait
log: push {{r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}}
ldr r4, ={self.LOG:#x}
ldr r5, [r4]
add r6, r5, #1
str r6, [r4], #4
and r5, r5, #3
add r4, r4, r5, lsl #5
ldr r5, ={self.STEP:#x}
ldr r5, [r5]
str r5, [r4], #4
stm r4!, {{r1, r2, r3}}
add r5, sp, #52
ldm r5, {{r1, r2, r3}}
ldr r6, [sp, #48]
stm r4!, {{r1, r2, r3, r6}}
ldm sp, {{r0, r1, r2, r3}}
b 0x25e634"""
        for a, w in asm.assemble(self.CODE, src):
            g.write(a, w)
        for k, hook in enumerate((0x2FFFC4, 0x300028, 0x2DACBC)):
            g.write(*asm.assemble(hook, f"bl {self.CODE + 4 * k:#x}")[0])
        g.write(*asm.assemble(0x25E630, f"b {self.CODE + 12:#x}")[0])
        g.write(self.STEP, 0)
        g.write(self.LOG, 0)
        g.write(self.CALL, 0)
        g.write(self.STOP, 0xFFFFFFFF)
        self.n = 0

    def now(self):
        return self.g.read(self.STEP)

    def goto(self, *args):
        """open a place (at the end of the step in course): 1200 event, 1300 place, 3000 puzzle, 1100 menu, ... with its arguments"""
        a = (list(args) + [-1] * 7)[:7]
        for i in range(6, -1, -1):
            self.g.write(self.CALL + 4 * i, a[i])

    def log(self, who=False):
        n, out = self.g.read(self.LOG), []
        for i in range(max(0, n - 4), n):
            out.append([self.g.read(self.LOG + 4 + 32 * (i & 3) + 4 * k, "s32") for k in range(8)])
        return n, [t[:7] + [hex(t[7])] if who else t[:7] for t in out]

    def fill(self, script, upto):
        import struct
        s = self.now()
        while self.n < min(s + self.N - 4, upto):
            self.n += 1
            k, st, t = (list(script(self.n) or ()) + [None] * 3)[:3]
            b = sum(self.BITS[x] for x in (k.split("+") if k else []))
            sx, sy = [int(v * 150) for v in (st or (0, 0))]
            tx, ty = t or (0xFFFF, 0xFFFF)
            self.g.write_bytes(self.RING + 12 * (self.n % self.N), struct.pack("<IhhHH", b, sx, sy, tx, ty))

    def play(self, script, stops, at=None, limit=3000):
        """run to each stop, call at(step) with the game stopped there"""
        g, left = self.g, sorted(stops)
        g.write(self.STOP, left[0])
        for i in range(limit):
            self.fill(script, 1 << 30)
            Emu3DS.step(g)
            if g.each:
                g.each()
            if self.now() == left[0]:
                for _ in range(6 * g.mult):
                    Emu3DS.step(g)
                if at:
                    at(left[0])
                left.pop(0)
                if not left:
                    return True
                g.write(self.STOP, left[0])
        return False
