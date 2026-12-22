"""Common bench setup for IE 1-2-3. The player's Retroid runs Azahar in New 3DS mode, so its .cst states
only load with citra_is_new_3ds = New 3DS (Old 3DS fails an assertion in kernel/memory.cpp)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "games3ds", "tools"))
from emu3ds import Emu3DS, OPTIONS  # noqa: E402

ROM = os.path.join(ROOT, "roms", "Inazuma Eleven 1-2-3.3ds")
OUT = os.path.join(ROOT, "out", "ie123")
STATES = os.path.join(ROOT, "games3ds", "ie123", "states")


def make_emu(state=None, new3ds=True, debug=False):
    opts = dict(OPTIONS)
    if new3ds:
        opts["citra_is_new_3ds"] = "New 3DS"
    if os.environ.get("BENCH_CPU"):          # emulated CPU clock in % (a slower one = passes that miss a VBlank)
        opts["citra_cpu_clock_percentage"] = os.environ["BENCH_CPU"]
    # IE_SAVEDIR=<dir under out/ie123> picks another bench save copy (e.g. save_ie2_1212, IE2 with encounters)
    save = os.path.join(OUT, os.environ.get("IE_SAVEDIR", "save"))
    emu = Emu3DS(ROM, options=opts, savedir=save, debug=debug)
    emu.run(1)
    if state:
        emu.load_state(state)
    return emu


def screens(emu):
    """(top, bottom) raw bytes of the current frame (default layout: 400x240 over 320x240)."""
    data, w, h, pitch = emu.fb
    return data[:pitch * (h // 2)], data[pitch * (h // 2):]


DRAWS = {0x195508: 0xF022E, 0x2815F4: 0xF022E, 0x2872D0: 0xF022E, 0x202974: 0xF022F}   # code.bin: PICA "draw" headers


def nodraw(emu, on=True):
    """Turn the game's draw commands into writes to an unused GPU register: black pictures, 2-5x faster, and the game's
    memory stays identical (checked over 600 VBlanks of match). Put them back (on=False) before saving a state."""
    for a, w in DRAWS.items():
        emu.write(a, 0x222 if on else w, 4)
