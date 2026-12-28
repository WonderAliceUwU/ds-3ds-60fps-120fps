"""3DS test bench: the Azahar libretro core (out/azahar/azahar_libretro.dylib) driven from
Python with ctypes. The 3DS equivalent of tools/ds.py.

    import sys; sys.path.insert(0, "games3ds/tools")
    from emu3ds import Emu3DS
    emu = Emu3DS("roms/Pokemon Omega Ruby.3ds")
    emu.run(600)                                   # 600 VBlanks (~10 s of 3DS time)
    emu.run(30, keys="A")                          # hold A for 30 frames
    emu.save_state("games3ds/oras/states/1.st")    # stored xz-compressed as 1.st.xz
    emu.load_state("games3ds/oras/states/1.st")
    emu.read(0x08C650C1, "u8"); emu.write(0x08C650C1, 0, 1)
    emu.screenshot("out/oras/shot.png")            # both screens, top above bottom

A "frame" is one retro_run() = one 3DS VBlank (~1/60 s), as in ds.py.

RAM access: the core's retro_get_memory_data / retro_cheat_set are empty stubs, so read/write
go through the emulator's own page table (Memory::PageTable::pointers, 2^20 host pointers, one per
4 KiB guest page). It is found once by scanning this process: locate the host copy of the game's
code.bin page at 0x00100000, then the 8-byte slot that points to it. Any mapped guest virtual
address (code 0x001xxxxx, heap 0x08xxxxxx, linear 0x14/0x30xxxxxx) then works. Writes to code
pages are NOT seen by already-compiled JIT blocks: patch code with IPS mods instead.

Core options default to a headless setup (Software renderer, JIT, HLE audio, single 1x layout).
Core logs go to out/azahar/azahar.log. Needs the core; see docs/3DS.md for how to fetch it.
"""
from __future__ import annotations

import ctypes as C
import lzma
import os
import struct
import sys
from typing import Dict, Iterable, Optional, Union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "out", "azahar")
CORE = os.path.join(OUT, "azahar_libretro.dylib")
# Same release (2127.1) built from source with the emu3ds watchpoint API (docs/3DS.md).
CORE_DEBUG = os.path.join(OUT, "azahar_debug_libretro.dylib")
# Fork rfandango/azahar-rf (branch experimental) with a local patch: the emulated display can refresh
# 2x (120 Hz VBlank) and every VBlank is presented (docs/3DS.md, "120 Hz bench"). Picked with
# EMU3DS_CORE=rf or core="rf"; EMU3DS_VBLANK_MULT=2 / vblank_mult=2 sets the refresh multiplier.
CORE_RF = os.path.join(OUT, "azahar_rf_libretro.dylib")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ENV_CB = C.CFUNCTYPE(C.c_bool, C.c_uint, C.c_void_p)
VIDEO_CB = C.CFUNCTYPE(None, C.c_void_p, C.c_uint, C.c_uint, C.c_size_t)
AUDIO_CB = C.CFUNCTYPE(None, C.c_int16, C.c_int16)
AUDIO_BATCH_CB = C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
POLL_CB = C.CFUNCTYPE(None)
INPUT_CB = C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)
LOG_CB = C.CFUNCTYPE(None, C.c_int, C.c_char_p)  # variadic: only the format string is read


class _Var(C.Structure):
    _fields_ = [("key", C.c_char_p), ("value", C.c_char_p)]


class _GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class _LogIface(C.Structure):
    _fields_ = [("log", LOG_CB)]


OPTIONS = {
    "citra_use_cpu_jit": "enabled",
    "citra_graphics_api": "Software",
    "citra_use_hw_shader": "disabled",
    "citra_use_shader_jit": "enabled",
    "citra_audio_emulation": "hle",
    "citra_resolution_factor": "1",
    "citra_layout_option": "default",       # top screen above bottom screen, 400x480
    "citra_render_3d": "off",
    "citra_is_new_3ds": "Old 3DS",
    "citra_region_value": "Auto",
    "citra_language_value": "English",
    "citra_use_virtual_sd": "enabled",
    "citra_use_libretro_save_path": "LibRetro Default",
    "citra_input_type": "none",
    "citra_use_disk_shader_cache": "disabled",
}

# libretro joypad ids. The 3DS buttons ZL/ZR are L2/R2.
KEYS = {"B": 0, "Y": 1, "SELECT": 2, "START": 3, "UP": 4, "DOWN": 5, "LEFT": 6, "RIGHT": 7,
        "A": 8, "X": 9, "L": 10, "R": 11, "ZL": 12, "ZR": 13}
TYPES = {"u8": "<B", "s8": "<b", "u16": "<H", "s16": "<h", "u32": "<I", "s32": "<i", "f32": "<f"}

_ENV_NAMES = {}  # cmd -> handler name (see _env)


def parse_keys(spec: Union[str, Iterable[str], None]):
    if not spec:
        return []
    if isinstance(spec, str):
        spec = spec.replace(",", "+").split("+")
    return [k.strip().upper() for k in spec if k.strip()]


class Emu3DS:
    _alive = False

    def __init__(self, rom: str, options: Optional[Dict[str, str]] = None, quiet: bool = True,
                 savedir: Optional[str] = None, debug: bool = False, core: Optional[str] = None,
                 vblank_mult: Optional[int] = None):
        """savedir: the core's save directory (its Azahar user dir is <savedir>/Azahar: nand, sdmc,
        cheats, load/mods). Default out/azahar/save. Use a separate one to test mods without
        affecting other bench runs; its azahar.log / stderr.log go next to it.
        debug: load CORE_DEBUG (needed for watch()). Its savestates are compatible with CORE's.
        core: "rf" loads CORE_RF (default: env EMU3DS_CORE, else the stock core); any other value is a
        path. vblank_mult (rf core only; default env EMU3DS_VBLANK_MULT, else 1): emulated VBlanks per
        1/60 s. One frame (run/step) is still one emulated VBlank, so at 2 a frame is 1/120 s."""
        if Emu3DS._alive:
            raise RuntimeError("one Emu3DS per process (libretro cores are singletons)")
        core = core or os.environ.get("EMU3DS_CORE")
        self.core = CORE_DEBUG if debug else CORE_RF if core == "rf" else (core or CORE)
        self.vblank_mult = int(vblank_mult or os.environ.get("EMU3DS_VBLANK_MULT") or 1)
        if self.core != CORE_RF and self.vblank_mult != 1:
            raise ValueError("vblank_mult needs the rf core (core='rf' or EMU3DS_CORE=rf)")
        if self.core == CORE_RF:
            # read once by the core's patched GPU::VBlankCallback
            os.environ["AZAHAR_VBLANK_MULT"] = str(self.vblank_mult)
            os.environ["AZAHAR_PRESENT_ALL"] = "1"
        if not os.path.exists(self.core):
            raise FileNotFoundError(f"{self.core} missing: see docs/3DS.md (Azahar libretro core)")
        self.rom = os.path.abspath(rom)
        self.opts = dict(OPTIONS, **(options or {}))
        self._b = {k: C.create_string_buffer(v.encode()) for k, v in self.opts.items()}
        self.sysdir = C.create_string_buffer(os.path.join(OUT, "system").encode())
        save = os.path.abspath(savedir) if savedir else os.path.join(OUT, "save")
        logs = os.path.dirname(save) if savedir else OUT
        self.savedir = C.create_string_buffer(save.encode())
        os.makedirs(os.path.join(OUT, "system"), exist_ok=True)
        os.makedirs(save, exist_ok=True)
        self.quiet = quiet
        self._logpath = os.path.join(logs, "azahar.log")
        self._log = open(self._logpath, "w", buffering=1)
        if not os.environ.get("EMU3DS_VERBOSE"):
            # dynarmic prints "Unhandled EXC_BAD_ACCESS" on C stderr for every fault swguard
            # absorbs: send C stderr to a file, keep Python's sys.stderr on the terminal.
            sys.stderr.flush()
            keep = os.dup(2)
            err = os.open(os.path.join(logs, "stderr.log"), os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
            os.dup2(err, 2)
            os.close(err)
            sys.stderr = os.fdopen(keep, "w", buffering=1)
        self.held = set()
        self.touch = None  # (x, y) on the bottom screen, or None
        self.stick = None  # circle pad (x, y), each -1.0..1.0 (y +1 = down), or None
        self.frame = 0
        self.fb = None  # (bytes, w, h)
        self._pt = None  # host address of the page table
        self._keep = []
        self.lib = lib = C.CDLL(self.core)
        lib.retro_load_game.restype = C.c_bool
        lib.retro_serialize_size.restype = C.c_size_t
        lib.retro_serialize.restype = C.c_bool
        lib.retro_serialize.argtypes = [C.c_void_p, C.c_size_t]
        lib.retro_unserialize.restype = C.c_bool
        lib.retro_unserialize.argtypes = [C.c_void_p, C.c_size_t]

        cbs = [ENV_CB(self._env), VIDEO_CB(self._video), AUDIO_CB(lambda l, r: None),
               AUDIO_BATCH_CB(lambda d, n: n), POLL_CB(lambda: None), INPUT_CB(self._input)]
        self._keep += cbs
        lib.retro_set_environment(cbs[0])
        lib.retro_set_video_refresh(cbs[1])
        lib.retro_set_audio_sample(cbs[2])
        lib.retro_set_audio_sample_batch(cbs[3])
        lib.retro_set_input_poll(cbs[4])
        lib.retro_set_input_state(cbs[5])
        self._guard = _install_guard(lib, self.core)
        lib.retro_init()
        self._gi = _GameInfo(self.rom.encode(), None, 0, None)
        if not lib.retro_load_game(C.byref(self._gi)):
            raise RuntimeError("retro_load_game failed (see out/azahar/azahar.log)")
        Emu3DS._alive = True
        import atexit
        atexit.register(self.close)

    def close(self):
        """Stop the core before Python finalizes: its threads (log, renderer) call back into
        Python and crash the interpreter at exit otherwise."""
        if Emu3DS._alive:
            Emu3DS._alive = False
            self.lib.retro_unload_game()
            self.lib.retro_deinit()
            self._log.close()

    # ---------- libretro callbacks ----------
    def _env(self, cmd, data):
        c = cmd & 0xFFFF
        if c == 15:  # GET_VARIABLE
            v = C.cast(data, C.POINTER(_Var))[0]
            b = self._b.get(v.key.decode())
            if b is None:
                return False
            C.c_void_p.from_address(data + 8).value = C.addressof(b)  # retro_variable.value
            return True
        if c == 17:  # GET_VARIABLE_UPDATE
            C.cast(data, C.POINTER(C.c_bool))[0] = False
            return True
        if c == 10:  # SET_PIXEL_FORMAT
            self.pixfmt = C.cast(data, C.POINTER(C.c_int))[0]
            return self.pixfmt in (1, 2)  # XRGB8888, RGB565
        if c in (9, 31):  # system / save directory
            buf = self.sysdir if c == 9 else self.savedir
            C.cast(data, C.POINTER(C.c_void_p))[0] = C.addressof(buf)
            return True
        if c == 27:  # GET_LOG_INTERFACE
            cb = LOG_CB(self._logcb)
            self._keep.append(cb)
            C.cast(data, C.POINTER(_LogIface))[0].log = cb
            return True
        if c == 3:  # GET_CAN_DUPE
            C.cast(data, C.POINTER(C.c_bool))[0] = True
            return True
        if c in (16, 6, 11, 35, 37, 32, 8, 18, 44):  # vars, message, descriptors, geometry...
            return True
        if c == 56:  # GET_PREFERRED_HW_RENDER -> none
            C.cast(data, C.POINTER(C.c_uint))[0] = 0
            return True
        self._logcb(9, f"unhandled env {cmd:#x}\n".encode())
        return False

    LOG_CAP = 20 << 20  # a crashed guest logs an exception dump per instruction: cap the file

    def _logcb(self, lvl, fmt):
        if self._log.closed or self._log.tell() > self.LOG_CAP:
            return
        self._log.write(fmt.decode(errors="replace"))
        if self._log.tell() > self.LOG_CAP:
            self._log.write("\n[log capped at 20 MB by emu3ds]\n")

    def _video(self, data, w, h, pitch):
        if data and data != C.c_void_p(-1).value:
            self.fb = (C.string_at(data, pitch * h), w, h, pitch)

    def _input(self, port, device, index, id_):
        if port != 0:
            return 0
        if device == 1:  # joypad
            if id_ == 256:  # bitmask
                return sum(1 << KEYS[k] for k in self.held)
            for k in self.held:
                if KEYS[k] == id_:
                    return 1
            return 0
        if device == 5 and index == 0 and self.stick and id_ in (0, 1):  # left analog = circle pad
            return int(max(-1.0, min(1.0, self.stick[id_])) * 0x7FFF)
        if device == 6 and self.touch:  # pointer: -0x7fff..0x7fff over the whole frame
            x, y = self.touch
            fw, fh = (self.fb[1], self.fb[2]) if self.fb else (400, 480)
            # default layout: bottom screen (320x240) centred under the top one
            px = (fw - 320) // 2 + x
            py = fh // 2 + y
            if id_ == 0:
                return int(px * 0xFFFE / fw - 0x7FFF)
            if id_ == 1:
                return int(py * 0xFFFE / fh - 0x7FFF)
            if id_ == 2:
                return 1
        return 0

    # ---------- running ----------
    def step(self, keys=None):
        self.held = set(parse_keys(keys))
        self.lib.retro_run()
        self.frame += 1

    def run(self, frames: int, keys=None):
        for _ in range(frames):
            self.step(keys)

    # RasterizerSoftware's vtable slot for AddTriangle in the stock 2127.1 core: (slot, function, an empty method)
    _ADD_TRIANGLE = (0x10B7C80, 0xBB5A34, 0xBB6D24)

    def draw(self, on: bool):
        """Turn the software renderer's triangles off or on. Off, the game runs the same but the
        pictures keep their old pixels: 20-100 times faster in 3D scenes, to travel through a game. Turn it on a
        few frames before a screenshot."""
        if hasattr(self.lib, "emu3ds_video"):  # the bench cores also leave out vertices, transfers and pictures
            self.lib.emu3ds_video(int(on))
        side = self.core + ".draw.json"  # cores built here: games3ds/tools/prepare_core.py writes it
        if os.path.exists(side):
            import json
            with open(side) as f:
                slot, fn, empty = json.load(f)
        elif self.core in (CORE, CORE_DEBUG):
            slot, fn, empty = self._ADD_TRIANGLE
        else:
            raise ValueError("draw(): run games3ds/tools/prepare_core.py on this core")
        base = self._guard.base
        word = C.c_uint64.from_address(base + slot)
        if word.value not in (base + fn, base + empty):
            raise RuntimeError("AddTriangle slot not found: another core build")
        page = (base + slot) & ~0x3FFF
        libc = C.CDLL(None)
        libc.mprotect.argtypes = [C.c_void_p, C.c_size_t, C.c_int]
        if libc.mprotect(page, 0x4000, 3):
            raise RuntimeError("mprotect failed: run games3ds/tools/prepare_core.py on this core")
        word.value = base + (fn if on else empty)

    def render(self, on: bool):
        """Switch the software rasterizer off / on (the emulated game cannot tell). Off is several times
        faster: use it to get somewhere or to log memory, and turn it on ~4 frames before a picture.
        Done by pointing RasterizerSoftware::AddTriangle's vtable slot at an empty function."""
        if not hasattr(self, "_addtri"):
            name = b"N10SwRenderer18RasterizerSoftwareE\0"
            raw = open(self.core, "rb").read()
            i = raw.find(name)
            if i < 0:
                name = b"N8SwRenderer18RasterizerSoftwareE\0"
                i = raw.find(name)
            base = self._base()
            lib = C.CDLL(None)
            na = base + i
            segs = [(base + a, n) for a, n in _data_sections(raw)]
            def refs(v):
                for a, n in segs:
                    b = C.string_at(a, n)
                    j = b.find(struct.pack("<Q", v))
                    while j >= 0:
                        yield a + j
                        j = b.find(struct.pack("<Q", v), j + 1)
            ti = [r - 8 for x in (na, na | 1 << 63) for r in refs(x)][0]
            slot = [r for r in refs(ti) if C.c_uint64.from_address(r - 8).value == 0][0] + 8 + 16
            pg = slot & ~0x3FFF
            lib.mach_vm_protect.argtypes = [C.c_uint, C.c_uint64, C.c_uint64, C.c_int, C.c_int]
            task = C.c_uint.in_dll(lib, "mach_task_self_").value
            if lib.mach_vm_protect(task, pg, 0x4000, 0, 3) != 0:
                raise RuntimeError("cannot make the vtable writable: run games3ds/tools/prepare_core.py on this core")
            self._addtri = (slot, C.c_uint64.from_address(slot).value,
                            C.cast(self._guard.swguard_nop, C.c_void_p).value)
        slot, real, nop = self._addtri
        C.c_uint64.from_address(slot).value = real if on else nop

    def triangles(self):
        """Triangles sent since the last call, with render(False): float32 array n x 3 x (x, y, u, v)."""
        import numpy as np
        n = C.c_long.in_dll(self._guard, "swguard_ntri")
        buf = (C.c_float * (12 * n.value)).in_dll(self._guard, "swguard_tri")
        out = np.frombuffer(bytes(buf), "<f4").reshape(-1, 3, 4)
        n.value = 0
        return out

    def _base(self):
        class _DlInfo(C.Structure):
            _fields_ = [("fname", C.c_char_p), ("fbase", C.c_void_p), ("sname", C.c_char_p),
                        ("saddr", C.c_void_p)]
        info, libc = _DlInfo(), C.CDLL(None)
        libc.dladdr.argtypes = [C.c_void_p, C.POINTER(_DlInfo)]
        libc.dladdr(C.cast(self.lib.retro_run, C.c_void_p), C.byref(info))
        return info.fbase

    # ---------- states ----------
    def save_state(self, path: str):
        path = path[:-3] if path.endswith(".xz") else path
        n = self.lib.retro_serialize_size()
        buf = C.create_string_buffer(n)
        if not self.lib.retro_serialize(buf, n):
            raise RuntimeError("retro_serialize failed")
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with lzma.open(path + ".xz", "wb", preset=1) as f:
            f.write(buf.raw)
        return path + ".xz"

    def load_state(self, path: str):
        if not path.endswith(".xz") and os.path.exists(path + ".xz"):
            path += ".xz"
        with (lzma.open if path.endswith(".xz") else open)(path, "rb") as f:
            raw = f.read()
        buf = C.create_string_buffer(raw, len(raw))
        if not self.lib.retro_unserialize(buf, len(raw)):
            raise RuntimeError("retro_unserialize failed")
        self._pt = None  # the page table may be rebuilt
        self.frame = 0

    # ---------- screenshots ----------
    def screenshot(self, path: str):
        from PIL import Image
        if not self.fb:
            raise RuntimeError("no frame yet")
        data, w, h, pitch = self.fb
        if self.pixfmt == 1:
            img = Image.frombuffer("RGBX", (w, h), data, "raw", "BGRX", pitch, 1).convert("RGB")
        else:
            img = Image.frombuffer("RGB", (w, h), data, "raw", "BGR;16", pitch, 1)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        img.save(path)
        return path

    # ---------- memory ----------
    def host(self, vaddr: int) -> int:
        """Host address of a guest virtual address (0 if unmapped)."""
        if self._pt is None:
            if hasattr(self.lib, "emu3ds_page_table"):  # the shared bench's rf core tells it
                self.lib.emu3ds_page_table.restype = C.c_uint64
                self._pt = self.lib.emu3ds_page_table() or None
                if self._pt is None:
                    raise RuntimeError("no game running")
            else:
                self._pt = _find_page_table(self.rom)
        p = C.c_uint64.from_address(self._pt + 8 * (vaddr >> 12)).value
        return p + (vaddr & 0xFFF) if p else 0

    def read_bytes(self, vaddr: int, n: int) -> bytes:
        out = b""
        while n > 0:
            k = min(n, 0x1000 - (vaddr & 0xFFF))
            h = self.host(vaddr)
            if not h:
                raise ValueError(f"unmapped guest address {vaddr:#010x}")
            out += C.string_at(h, k)
            vaddr += k
            n -= k
        return out

    def write_bytes(self, vaddr: int, data: bytes):
        i = 0
        while i < len(data):
            k = min(len(data) - i, 0x1000 - (vaddr & 0xFFF))
            h = self.host(vaddr)
            if not h:
                raise ValueError(f"unmapped guest address {vaddr:#010x}")
            C.memmove(h, data[i:i + k], k)
            vaddr += k
            i += k

    # ---------- watchpoints (debug core only) ----------
    def watch_add(self, addr: int, size: int = 4, reads: bool = False):
        """Start recording accesses to [addr, addr+size) (writes; reads too if asked). Uses
        Azahar's own watchpoint pages: the game runs normally, only slower on watched pages."""
        lib = self._debug_lib()
        if not lib.emu3ds_watch_add(addr, size, int(reads)):
            raise RuntimeError("emu3ds_watch_add failed (no current process?)")

    def watch_clear(self):
        self._debug_lib().emu3ds_watch_clear()

    def watch_hits(self):
        """-> [(kind "W"/"R", size, value, vaddr, pc, lr)] recorded since the last call."""
        lib = self._debug_lib()
        out = []
        buf = (C.c_uint32 * (6 * 4096))()
        while True:
            n = lib.emu3ds_watch_hits(buf, 4096)
            for i in range(n):
                va, size, val, pc, lr, w = buf[6 * i:6 * i + 6]
                out.append(("W" if w else "R", size, val, va, pc, lr))
            if n < 4096:
                return out

    def watch(self, addr: int, size: int = 4, frames: int = 1, keys=None, reads: bool = False,
              each=None):
        """Who writes (or reads) [addr, addr+size) during the next `frames` VBlanks.
        -> [(kind, size, value, vaddr, pc, lr)]. pc: with the JIT it is the last PC dynarmic
        synced (usually the start of the basic block, the access is at or after it); lr is the
        caller. For the exact instruction use Emu3DS(..., debug=True,
        options={"citra_use_cpu_jit": "disabled"}) (interpreter, slower)."""
        self.watch_add(addr, size, reads)
        try:
            for _ in range(frames):
                self.step(keys)
                if each:
                    each(self)
        finally:
            hits = self.watch_hits()
            self.watch_clear()
        return hits

    def _debug_lib(self):
        lib = self.lib
        if not hasattr(lib, "emu3ds_watch_add"):
            raise RuntimeError("watchpoints need the debug core: Emu3DS(rom, debug=True)")
        if not getattr(self, "_dbg_types", False):
            lib.emu3ds_watch_add.argtypes = [C.c_uint32, C.c_uint32, C.c_int]
            lib.emu3ds_watch_add.restype = C.c_int
            lib.emu3ds_watch_hits.argtypes = [C.POINTER(C.c_uint32), C.c_size_t]
            lib.emu3ds_watch_hits.restype = C.c_size_t
            self._dbg_types = True
        return lib

    def read(self, vaddr: int, typ: str = "u32"):
        fmt = TYPES[typ]
        return struct.unpack(fmt, self.read_bytes(vaddr, struct.calcsize(fmt)))[0]

    def write(self, vaddr: int, value, size: int = 4):
        if isinstance(value, float):
            self.write_bytes(vaddr, struct.pack("<f", value))
        else:
            self.write_bytes(vaddr, (value & ((1 << 8 * size) - 1)).to_bytes(size, "little"))


# ---------- page table discovery ----------
def _regions():
    """(address, size) of every readable mapped region of this process."""
    libc = C.CDLL(None)
    task = C.c_uint.in_dll(libc, "mach_task_self_").value
    fn = libc.mach_vm_region
    fn.argtypes = [C.c_uint, C.POINTER(C.c_uint64), C.POINTER(C.c_uint64), C.c_int,
                   C.c_void_p, C.POINTER(C.c_uint), C.POINTER(C.c_uint)]
    addr, size = C.c_uint64(0), C.c_uint64(0)
    info = (C.c_int * 16)()
    while True:
        cnt, obj = C.c_uint(9), C.c_uint(0)
        if fn(task, C.byref(addr), C.byref(size), 9, info, C.byref(cnt), C.byref(obj)) != 0:
            return
        if info[0] & 1:  # VM_PROT_READ
            yield addr.value, size.value
        addr.value += size.value


def _scan(needle: bytes, align: int = 8):
    """Yield host addresses (8-byte aligned) where `needle` occurs. Reads with mach_vm_read_overwrite, which
    fails cleanly on pages that are not really readable instead of crashing. The first 8 bytes are compared
    with numpy (bytes.find took 30 s on a needle that starts with zeros), biggest regions first."""
    import numpy as np
    libc = C.CDLL(None)
    task = C.c_uint.in_dll(libc, "mach_task_self_").value
    rd = libc.mach_vm_read_overwrite
    rd.argtypes = [C.c_uint, C.c_uint64, C.c_uint64, C.c_uint64, C.POINTER(C.c_uint64)]
    chunk = 32 << 20
    tmp = C.create_string_buffer(chunk + 0x10000)
    view = np.frombuffer(tmp, np.uint8)
    first = np.frombuffer(needle[:8], np.uint64)[0]
    got = C.c_uint64()
    regs = [(b, s) for b, s in _regions() if s <= (4 << 30) and not 0x180000000 <= b < 0x300000000]
    for base, size in sorted(regs, key=lambda r: -r[1]):
        for off in range(0, size, chunk):
            n = min(chunk + len(needle) - 1, size - off)
            if rd(task, base + off, n, C.addressof(tmp), C.byref(got)) != 0:
                continue
            k = got.value & ~7
            for i in np.nonzero(view[:k].view(np.uint64) == first)[0].tolist():
                if tmp[8 * i:8 * i + len(needle)] == needle and (base + off + 8 * i) % align == 0:
                    yield base + off + 8 * i


def _scan_ptrs(values):
    """Yield (host address, value) of the 8-aligned words equal to one of `values`: one pass for all of them."""
    import numpy as np
    libc = C.CDLL(None)
    task = C.c_uint.in_dll(libc, "mach_task_self_").value
    rd = libc.mach_vm_read_overwrite
    rd.argtypes = [C.c_uint, C.c_uint64, C.c_uint64, C.c_uint64, C.POINTER(C.c_uint64)]
    chunk = 32 << 20
    tmp = C.create_string_buffer(chunk)
    arr = np.frombuffer(tmp, dtype="<u8")
    got = C.c_uint64()
    for base, size in list(_regions()):
        if size > (4 << 30) or 0x180000000 <= base < 0x300000000 or base % 8:
            continue
        for off in range(0, size, chunk):
            n = min(chunk, size - off) & ~7
            if rd(task, base + off, n, C.addressof(tmp), C.byref(got)) != 0:
                continue
            a = arr[:got.value // 8]
            for v in values:
                for i in np.flatnonzero(a == v):
                    yield base + off + 8 * int(i), v


def _code_page(rom: str) -> bytes:
    """First 4 KiB of the decompressed code.bin (guest 0x00100000), cached in out/azahar/."""
    with open(rom, "rb") as f:
        f.seek(0x108)  # NCSD media id = title id
        tid = f.read(8)[::-1].hex()
    cache = os.path.join(OUT, f"code-{tid}.page")
    if not os.path.exists(cache):
        import ctr
        import contextlib
        import io
        tmp = cache + ".bin"
        with contextlib.redirect_stdout(io.StringIO()):
            ctr.code(rom, tmp)
        with open(tmp, "rb") as f, open(cache, "wb") as g:
            g.write(f.read(0x1000))
        os.remove(tmp)
    return open(cache, "rb").read()


def _install_guard(lib, core: str = CORE) -> None:
    """Install games3ds/tools/swguard.c (built into out/azahar/swguard.dylib on first use): a
    SIGSEGV handler that turns faulting texture reads in the core's software renderer into zeros.

    Azahar's software renderer reads textures without bounds checks. In ORAS's opening cinematic
    (~2000 frames after the language menu) a texture lookup lands far outside the 3DS memory blocks
    and killed the process (SIGSEGV in "SwRenderer workers", core offset 0xbb215c; same in Old and
    New 3DS mode; padding the host gaps did not help because they move). Only pixels change."""
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "swguard.c")
    dylib = os.path.join(OUT, "swguard.dylib")
    if not os.path.exists(dylib) or os.path.getmtime(dylib) < os.path.getmtime(src):
        import subprocess
        subprocess.run(["clang", "-O2", "-shared", "-o", dylib, src], check=True)
    g = C.CDLL(dylib)
    g.swguard_install.argtypes = [C.c_uint64, C.c_uint64]
    g.swguard_count.restype = C.c_long

    class _DlInfo(C.Structure):
        _fields_ = [("fname", C.c_char_p), ("fbase", C.c_void_p), ("sname", C.c_char_p),
                    ("saddr", C.c_void_p)]
    info = _DlInfo()
    libc = C.CDLL(None)
    libc.dladdr.argtypes = [C.c_void_p, C.POINTER(_DlInfo)]
    libc.dladdr(C.cast(lib.retro_run, C.c_void_p), C.byref(info))
    lo, size = _text_section(core)
    if g.swguard_install(info.fbase + lo, info.fbase + lo + size) != 0:
        raise RuntimeError("swguard_install failed")
    g.base = info.fbase
    return g


def _data_sections(raw):
    """[(vmaddr, size)] of the __DATA* segments of a thin 64-bit Mach-O."""
    ncmds, off, out = struct.unpack_from("<I", raw, 16)[0], 32, []
    for _ in range(ncmds):
        cmd, size = struct.unpack_from("<II", raw, off)
        if cmd == 0x19 and raw[off + 8:off + 24].startswith(b"__DATA"):
            out.append(struct.unpack_from("<QQ", raw, off + 24))
        off += size
    return out


def _text_section(path):
    """(vmaddr, size) of __TEXT,__text in a thin 64-bit Mach-O."""
    with open(path, "rb") as f:
        hdr = f.read(32)
        ncmds = struct.unpack_from("<I", hdr, 16)[0]
        cmds = f.read(struct.unpack_from("<I", hdr, 20)[0])
    off = 0
    for _ in range(ncmds):
        cmd, size = struct.unpack_from("<II", cmds, off)
        if cmd == 0x19:  # LC_SEGMENT_64
            nsect = struct.unpack_from("<I", cmds, off + 64)[0]
            for k in range(nsect):
                sec = off + 72 + 80 * k
                if cmds[sec:sec + 16].rstrip(b"\0") == b"__text":
                    return struct.unpack_from("<QQ", cmds, sec + 32)
        off += size
    raise RuntimeError("no __text section")


def _safe_read(addr: int, n: int) -> Optional[bytes]:
    libc = C.CDLL(None)
    task = C.c_uint.in_dll(libc, "mach_task_self_").value
    rd = libc.mach_vm_read_overwrite
    rd.argtypes = [C.c_uint, C.c_uint64, C.c_uint64, C.c_uint64, C.POINTER(C.c_uint64)]
    buf, got = C.create_string_buffer(n), C.c_uint64()
    if not addr or rd(task, addr, n, C.addressof(buf), C.byref(got)) != 0 or got.value != n:
        return None
    return buf.raw


def _find_page_table(rom: str) -> int:
    page = _code_page(rom)
    found = []
    # match the page's first 0x400 bytes only: a mod may patch code further into the first page
    second = {h: _safe_read(h + 0x1000, 0x1000) for h in _scan(page[:0x400], 0x1000)}
    for slot, h in list(_scan_ptrs(list(second))):
        pt = slot - 8 * 0x100
        head = _safe_read(pt, 8 * 0x102)
        if head is None:
            continue
        first, nxt = struct.unpack_from("<QQ", head, 8 * 0x100)
        # nothing mapped at guest page 0, and the next slot maps the next code page
        if struct.unpack_from("<Q", head)[0] == 0 and first == h and \
                second[h] is not None and _safe_read(nxt, 0x1000) == second[h]:
            found.append((pt, h))
    if not found:
        raise RuntimeError("page table not found (is the game booted?)")
    # After load_state the boot-time table can still be in memory (same code pages, but no CROs
    # and little heap): take the candidate that maps the most of the application heap (0x08000000-0x0FFFFFFF),
    # then the most mapped pages. (Most pages alone picked a stale table without the heap on an IE2 state
    # of the azahar-rf core.)
    # A stale table is freed memory and may hold other data: count only words near the code's host address.
    return max(found, key=lambda c: (_near_pages(c[0] + 8 * 0x8000, 0x8000, c[1]), _near_pages(c[0], 0x100000, c[1])))[0]


def _near_pages(addr: int, n: int, h: int) -> int:
    import numpy as np
    raw = _safe_read(addr, 8 * n)
    if raw is None:
        return -1
    a = np.frombuffer(raw, dtype="<u8")
    return int(((a > h - (1 << 30) if h > (1 << 30) else a > 0) & (a < h + (1 << 30)) & (a % 0x1000 == 0)).sum())
