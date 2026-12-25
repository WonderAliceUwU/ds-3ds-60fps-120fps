"""WideMelon 120's core as a Python object, to drive a game without a window: frames, buttons, touches, memory, save
states, codes, and hooks on code and memory. The 120 fps codes only work in this core (DeSmuME, `ds.py`, has no 120 Hz).

    from wm import M, exec_on, mem_on
    m = M("nsmb120", refresh=2, arm9=4, state="map")    # refresh 1 = 60 Hz, 2 = 120 Hz; arm9 1, 2, 4, or 0 = automatic
    m.f("RIGHT+B", n=30)                                 # 30 pictures with those buttons; touch=(x, y) for the stylus
    m.w(0x02000000, 1); m.r(0x02000000); m.ram           # memory: write, read, the 4 MB as a numpy array
    m.shot("out/a.png"); m.save("place")                 # states: out/<game>/st/<name>.mln

Build it once with tools/wm120/build.sh. ONE emulator at a time per process (the hooks are shared): run several processes
to use the other cores. A picture is one refresh of the screen: at 120 Hz two of them are 1/60 s."""
import ctypes as C
import glob
import json
import os
import subprocess

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.environ.get("WM") or next(iter(glob.glob(os.path.join(ROOT, "out", "wm120", "libwm.*"))), None)
if not LIB:
    raise SystemExit("The core is not built: run tools/wm120/build.sh")
L = C.CDLL(LIB)
P, U = C.c_void_p, C.c_uint32
for _n, _r, _a in [
        ("new", P, [C.c_char_p] * 2), ("cfg", None, [C.c_int] * 2), ("frame", C.c_int, [P, U, C.c_int, C.c_int]),
        ("keys", None, [P, U, C.c_int, C.c_int]), ("fb", P, [P, C.c_int]), ("ram", P, [P]), ("dtcm", P, [P]), ("itcm", P, [P]), ("vram", P, [P, C.c_int]),
        ("oam", P, [P]), ("pal", P, [P]), ("r32", U, [P, U]), ("r16", U, [P, U]), ("w32", None, [P, U, U]),
        ("regs", P, [P]), ("lag", U, [P]), ("snd", C.c_long, [P, C.POINTER(P)]), ("sndclr", None, [P]),
        ("keyat", None, [C.c_int, U]), ("regs2d", None, [P, P]), ("view", None, [P, C.c_int]), ("wide", None, [P, C.c_int, C.c_int]), ("side", P, [P, C.c_int, C.c_int]), ("wide2d", U, [P]), ("polys", C.c_int, [P, P, C.c_int]),
        ("save", C.c_long, [P, C.c_char_p]), ("load", C.c_int, [P, C.c_char_p]), ("codes", None, [P, P, C.c_int]),
        ("exec", None, [U, C.c_int]), ("exec_off", None, []), ("mem", None, [U, U, C.c_int]), ("mem_off", None, []),
        ("events", C.c_long, [C.POINTER(P)]), ("evclr", None, []), ("cb", None, [P])]:
    _f = getattr(L, "wm_" + _n)
    _f.restype, _f.argtypes = _r, _a
KEY = dict(A=1, B=2, SELECT=4, START=8, RIGHT=0x10, LEFT=0x20, UP=0x40, DOWN=0x80, R=0x100, L=0x200, X=0x400, Y=0x800)
EVENT = np.dtype([(n, "<u4") for n in "pc lr addr val kind line sp r0 r1 r2 r3".split()])
CALLBACK = C.CFUNCTYPE(None, U, C.POINTER(U))


def keys(s):
    return s if isinstance(s, int) else sum(KEY[x] for x in s.split("+")) if s and s != "_" else 0


def rgb(a):
    return np.stack([a >> 16 & 255, a >> 8 & 255, a & 255], -1).astype("u1")


def array(p, n, t="u1"):
    return np.ctypeslib.as_array(C.cast(p, C.POINTER(C.c_uint8)), (n,)).view(t)


def words(path):
    """The pairs of a codes.txt, as numbers."""
    out = []
    for line in open(path):
        q = line.split("#")[0].split()
        if len(q) == 2:
            try:
                out += [int(q[0], 16), int(q[1], 16)]
            except ValueError:
                pass
    return out


def rom_path(rel):
    """The ROM of game.json; from a worktree without roms/, the main checkout's copy."""
    git = subprocess.run(["git", "-C", ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir"], capture_output=True, text=True).stdout.strip()
    for base in (ROOT, os.path.dirname(git)):
        if os.path.exists(os.path.join(base, rel)):
            return os.path.join(base, rel)
    raise SystemExit(f"{rel} is missing (tools/rom.py fetches it)")


class Game:
    def __init__(self, name):
        self.name = os.path.basename(name.rstrip("/"))
        self.dir = os.path.join(ROOT, "games", self.name)
        self.json = json.load(open(os.path.join(self.dir, "game.json")))
        self.bench = self.json.get("bench", {})
        self.rom = rom_path(self.json["rom"])
        self.codes = os.path.join(self.dir, "codes.txt")
        self.out = os.path.join(ROOT, "out", self.name)
        os.makedirs(os.path.join(self.out, "st"), exist_ok=True)

    def state(self, s):
        return s if os.sep in s else os.path.join(self.out, "st", s + ".mln")


class M:
    def __init__(self, game, refresh=1, arm9=1, state=None, codes=None, sav=None):
        """codes: True for the game's codes.txt, or a path. sav: a save file (default: the .sav next to the ROM, if any)."""
        self.g = g = game if isinstance(game, Game) else Game(game)
        self.cfg = (refresh, arm9)
        L.wm_cfg(refresh, arm9)
        sav = os.path.splitext(g.rom)[0] + ".sav" if sav is None else sav
        self.p = L.wm_new(g.rom.encode(), sav.encode() if os.path.exists(sav) else b"")
        self.now, self.t = 1, 0.0                 # refresh in use (the game may ask for 120), seconds played
        self.ram = array(L.wm_ram(self.p), 0x400000)
        self.dtcm = array(L.wm_dtcm(self.p), 0x4000)
        self.itcm = array(L.wm_itcm(self.p), 0x8000)
        if state:
            self.load(state)
        if codes:
            self.codes(g.codes if codes is True else codes)

    def codes(self, path):
        a = np.array(words(path) if path else [], "<u4")
        L.wm_codes(self.p, a.ctypes.data, len(a))

    def f(self, k=0, touch=None, n=1):
        L.wm_cfg(*self.cfg)
        for _ in range(n):
            self.now = L.wm_frame(self.p, keys(k), *(touch or (-1, -1)))
            self.t += 1 / (59.8260982880808 * self.now)

    def load(self, s):
        if not L.wm_load(self.p, self.g.state(s).encode()):
            raise SystemExit(f"cannot load the state {self.g.state(s)}")

    def save(self, s):
        L.wm_save(self.p, self.g.state(s).encode())

    def screens(self):
        return np.stack([array(L.wm_fb(self.p, i), 256 * 192 * 4, "<u4").reshape(192, 256).copy() for i in (0, 1)])

    def wide(self, width=342, screens=1):
        """Room for wider screens (1 top, 2 bottom, 3 both), for a game that asks with 0x04FFFA84. 3D in the sides: only in glhost."""
        L.wm_wide(self.p, width, screens)

    def side(self, screen=0):
        """The left and right strips of a wide screen (2D only)."""
        n = L.wm_wide2d(self.p) & 0xFF
        return [array(L.wm_side(self.p, screen, i), 256 * 192 * 4, "<u4").reshape(192, 256)[:, :n].copy() for i in (0, 1)]

    def r(self, a):
        return L.wm_r32(self.p, a)

    def rh(self, a):
        return L.wm_r16(self.p, a)

    def w(self, a, v):
        L.wm_w32(self.p, a, v)

    def regs(self):
        return array(L.wm_regs(self.p), 64, "<u4")

    def vram(self, bank):
        return array(L.wm_vram(self.p, bank), ([0x20000] * 4 + [0x10000, 0x4000, 0x4000, 0x8000, 0x4000])[bank])

    oam = property(lambda s: array(L.wm_oam(s.p), 0x800))
    pal = property(lambda s: array(L.wm_pal(s.p), 0x800))

    def layers(self):
        """Per engine (main, sub): DISPCNT, 4 BGCNT, 4 x, 4 y, 2 x and 2 y of the affine layers, of the next picture."""
        g = np.zeros(80, "<i4")
        L.wm_regs2d(self.p, g.ctypes.data)
        return g[:34].reshape(2, 17)

    def polygons(self):
        """The 3D polygons on screen: texture, palette, corners, x, y of the middle in pixels."""
        a = np.zeros((2048, 5), "<i4")
        n = L.wm_polys(self.p, a.ctypes.data, 2048)
        a = a[:n].astype(float)
        a[:, 3:] /= 256
        return a

    def sound(self):
        """Stereo samples since the last call."""
        q = P()
        n = L.wm_snd(self.p, C.byref(q))
        a = array(q, n * 4, "<i2").reshape(-1, 2).copy() if n else np.zeros((0, 2), "<i2")
        L.wm_sndclr(self.p)
        return a

    def shot(self, path, z=1):
        sheet([self.screens()], path, 1, z)


def sheet(pictures, path, cols=6, z=1):
    """Several pictures (both screens) in one image: look at one sheet instead of twenty files."""
    from PIL import Image
    ims = [rgb(np.concatenate(list(a))) for a in pictures]
    cols = min(cols, len(ims))
    w = Image.new("RGB", (260 * cols, 388 * ((len(ims) + cols - 1) // cols)))
    for i, a in enumerate(ims):
        w.paste(Image.fromarray(a), (i % cols * 260, i // cols * 388))
    w.resize((w.width * z, w.height * z), 0).save(path)


# Hooks: every pass is an event with pc, lr, the line of the screen and r0-r3. Reads and writes also have addr and val.
def exec_on(*addresses):
    for a in addresses:
        L.wm_exec(a, 1)


def mem_on(lo, hi, reads=False):
    """Who writes (or reads) lo..hi? Seconds, where taking codes out one by one is half an hour."""
    L.wm_mem(lo, hi, 2 if reads else 1)


def hooks_off():
    L.wm_exec_off()
    L.wm_mem_off()
    L.wm_cb(None)


def events(clear=True):
    q = P()
    n = L.wm_events(C.byref(q))
    a = array(q, n * EVENT.itemsize).copy().view(EVENT) if n else np.zeros(0, EVENT)
    if clear:
        L.wm_evclr()
    return a
