"""Pokemon Ranger 120 against the original, one logic step at a time, in WideMelon 120's core on a computer.

    python games/ranger120/notes/compare.py STATE INPUT STEPS [CLOCK] [SEED]

STATE  savestate made by this library (Emu.save), without the codes on: "clean" (see below)
INPUT  keys held ("LEFT+UP", "" for none), "rnd" (random walking, buttons and taps), "scr" (stylus scribbles, for
       captures), "mix" (both in turns), or a .pkl list with one touch (x, y) or None a step
CLOCK  ARM9 clock, 1, 2 or 4 (default 2)

    python games/ranger120/notes/compare.py STATE delay KEY_OR_X,Y [WARMUP_STEPS] [CLOCK]

ms from a press to the start of the first picture that shows it, for 8 phases of the press.

Both get the same input at the same step. It prints the steps whose real picture differs, the steps that took more than
one picture in the original (loads) and the words of the game's heap that differ at the end.

The library: apply host_lib.diff to a COPY of widemelon-120 (never to the checkout), build target `nh` as
tools/host/CMakeLists.txt says, and give it in HOSTLIB. It is loaded twice, because its settings are global.
-DWITHJIT=ON builds it with the recompiler, as on a device; the steps cannot be followed there (no hooks).

A state saved while the codes run may hold return addresses into the caves: load it with codes off and the display at
60 Hz (refresh=1), run a few pictures, call clean() and save again.
"""
import ctypes as C
import lzma
import math
import os
import pickle
import random
import shutil
import sys
import tempfile

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_codes  # noqa: E402

ROM = os.path.join(ROOT, "roms/Pokemon Ranger.nds")
CODES = os.path.join(ROOT, "games/ranger120/codes.txt")
LIB = os.environ.get("HOSTLIB", "libnh.dylib")
KEYS = dict(A=1, B=2, SELECT=4, START=8, RIGHT=16, LEFT=32, UP=64, DOWN=128, R=256, L=512, X=1024, Y=2048)
HZ, LATE = (build_codes.DATA + build_codes.SYM[n] for n in ("HZ", "LATE"))
STEP = 0x020014C0
GAME = {0x02001238: 0xF942F000, 0x02001240: 0xF0001C20, 0x02001244: 0x4838F927, 0x020218AC: 0xE92D4FF0,
        0x02055D08: 0xE92D4FF0, 0x020B1118: 0xE92D4000, 0x020CD4FC: 0xE59F0004, 0x01FF838C: 0xE92D4FF0,
        0x01FFEF2C: 0xE92D47F0, 0x01FF8B04: 0xE92D4030, 0x020292A0: 0xE92D4070, 0x020B6780: 0xE92D4000, 0x020B1174: 0xE12FFF1E, 0x01FFEC6C: 0xE92D4000, 0x02026978: 0xE1D0E0F8,
        **dict(zip(range(0x020E457C, 0x020E45A0, 4), (0x4332314E, 0x61726168, 0x72657463, 0x3372674D, 0x6E6F4331,
                                                      0x6C6F7274, 0x61656C43, 0x35332472, 0x63343637)))}


class Emu:
    def __init__(self, refresh, clock, state=None, codes=None, lib=LIB):
        """refresh: 0 = as the game asks, 1 = 60 Hz only, 2 = always 120"""
        self.L = lib = C.CDLL(os.path.abspath(lib))
        for n in ("open", "ram", "itcm"):
            getattr(lib, "nh_" + n).restype = C.c_void_p
        lib.nh_r32.restype = C.c_uint32
        self.h = C.c_void_p(lib.nh_open(ROM.encode(), b"", refresh, clock))
        view = lambda f, n: np.ctypeslib.as_array(C.cast(C.c_void_p(f(self.h)), C.POINTER(C.c_uint8)), (n,))
        self.ram, self.itcm = view(lib.nh_ram, 0x400000), view(lib.nh_itcm, 0x8000)
        if codes:
            w = [int(x, 16) for ln in open(codes) if ln[:1] not in "#\n" for x in ln.split()[:2]]
            a = np.array(w, "<u4")
            lib.nh_codes(self.h, a.ctypes.data_as(C.c_void_p), len(a))
        if state:
            d = lzma.open(state).read() if state.endswith(".xz") else open(state, "rb").read()
            lib.nh_load(self.h, d, len(d))

    def frame(self, keys=0, touch=None):
        x, y = touch or (-1, -1)
        return self.L.nh_frame(self.h, keys, int(x), int(y))

    def picture(self):
        a = np.empty((2, 192, 256), "<u4")
        self.L.nh_pic(self.h, a.ctypes.data_as(C.c_void_p))
        return a

    def r32(self, a):
        return self.L.nh_r32(self.h, a)

    def save(self, path):
        b = C.create_string_buffer(24 << 20)
        n = self.L.nh_save(self.h, b, 24 << 20)
        with lzma.open(path, "wb", preset=1) as f:
            f.write(b.raw[:n])


def clean(e):
    """The game's own instructions back, and the memory of the caves empty."""
    for a, v in GAME.items():
        m, o = (e.itcm, a & 0x7FFF) if a < 0x02000000 else (e.ram, a - 0x02000000)
        m[o:o + 4] = np.frombuffer(v.to_bytes(4, "little"), "u1")
    e.ram[build_codes.BASE - 0x02000000:build_codes.END - 0x02000000] = 0


class Run:
    def __init__(self, patch, clock, state, lib):
        self.e = Emu(0 if patch else 1, clock, state, CODES if patch else None, lib)
        self.patch, self.last, self.late = patch, None, False
        clean(self.e)
        self.e.L.nh_exec(STEP)

    def step(self, keys, touch):
        """Runs until the next step of the logic. real = the last whole picture, half = the one next to it (before it
        if the step waited: late). The real picture of a step that waited is the one of a step later."""
        cur, ev = self.last if self.last is not None else self.e.picture(), C.create_string_buffer(1 << 16)
        for n in range(1, 400):
            prev = cur
            self.e.frame(keys, touch)
            cur = self.e.picture()
            if self.e.L.nh_events(ev, 500):
                break
        at120 = self.patch and self.e.r32(HZ) == 1
        self.late, self.last = at120 and self.e.r32(LATE) == 1, cur
        self.real, self.half = (cur, prev) if self.late else (prev if at120 else cur, cur)
        return n


def inputs(kind, n, seed):
    r, o = random.Random(seed), []
    if kind == "mix":
        while len(o) < n:
            o += inputs("rnd", 500, seed * 1000 + len(o)) + inputs("scr", 400, seed * 1000 + len(o))
    elif kind == "rnd":
        while len(o) < n:
            c, d = r.random(), r.randint(4, 40)
            if c < .6:
                o += [(sum(KEYS[q] for q in r.sample(["UP", "DOWN", "LEFT", "RIGHT"], r.choice([1, 1, 2]))), None)] * d
            elif c < .8:
                o += [(KEYS[r.choice("ABXYLR") if r.random() < .9 else "START"], None)] * r.randint(1, 8) + [(0, None)] * 5
            elif c < .9:
                o += [(0, (r.randint(5, 250), r.randint(5, 186)))] * r.randint(1, 10) + [(0, None)] * 4
            else:
                o += [(0, None)] * d
    elif kind == "scr":
        while len(o) < n:
            cx, cy, ra, ph = r.randint(70, 190), r.randint(50, 140), r.randint(8, 60), r.random() * 6
            w = r.choice([-1, 1]) * r.uniform(.12, .45)
            for j in range(r.randint(15, 130)):
                x, y = cx + ra * math.cos(ph + w * j), cy + ra * math.sin(ph + w * j)
                o.append((0, (int(min(250, max(4, x))), int(min(187, max(4, y))))))
            if r.random() < .6:
                o += [(0, None)] * r.randint(1, 25)
    elif kind.endswith(".pkl"):
        o = [(0, t) for t in pickle.load(open(kind, "rb"))] + [(0, None)] * n
    else:
        o = [(sum(KEYS[q] for q in kind.split("+") if q), None)] * n
    return o[:n]


def delay(state, what, warm=90, clock=2):
    keys, touch = (KEYS[what], None) if what in KEYS else (0, tuple(int(v) for v in what.split(",")))
    second = 59.8260982880808
    for patch in (False, True):
        out = []
        for phase in [None] + [.1 + i / 8 / second for i in range(8)]:
            r = Run(patch, clock, state, LIB)
            for _ in range(warm):
                r.step(0, None)
            t, pics = 0., []
            while t < .25:
                on = phase is not None and t >= phase - 1e-9
                n = r.e.frame(keys if on else 0, touch if on else None)
                pics.append((t, r.e.picture()[1]))
                t += 1 / second / (n or 1)
            if phase is None:
                base = pics
            else:
                out.append(next(round((t - phase) * 1000, 1) for (t, p), (_, q) in zip(pics, base) if (p != q).any()))
        print("patch   " if patch else "original", out, f"mean {np.mean(out):.1f} ms, worst {max(out)} ms")


def main():
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    if sys.argv[2] == "delay":
        return delay(sys.argv[1], sys.argv[3], *(int(v) for v in sys.argv[4:6]))
    state, kind, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    clock, seed = (int(v) for v in (sys.argv[4:6] + ["2", "0"][len(sys.argv[4:6]):]))
    with tempfile.TemporaryDirectory() as d:
        a, b = Run(False, clock, state, LIB), Run(True, clock, state, shutil.copy(LIB, os.path.join(d, "second.dylib")))
        bad, loads, at120, new, waited, was, was_late = [], [], 0, 0, 0, None, False
        for i, (k, t) in enumerate(inputs(kind, n, seed)):
            na = a.step(k, t)
            b.step(k, t)
            if i < 2:
                continue
            if na > 1:
                loads.append(i)
            if was is not None and (a.real != was).any() or not (b.late or was_late) and (a.real != b.real).any():
                bad.append(i)
            was, was_late = b.real if b.late else None, b.late
            waited += b.late
            at120 += b.e.r32(HZ)
            new += (b.half != b.real).any()
        heap = [e.ram[0x1DC100:0x3C0000].view("<u4") for e in (a.e, b.e)]
        print(f"{n} steps, {at120} at 120 Hz, {waited} waited for a newer input, {new} with a new picture in between; real pictures different: {len(bad)} "
              f"{bad[:10]}; loads at {loads[:10]}; heap words different: {(heap[0] != heap[1]).sum()}")


if __name__ == "__main__":
    main()
