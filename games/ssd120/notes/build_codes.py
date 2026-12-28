"""Builds games/ssd120/codes.txt from caves/*.s and the patch list below. Never edit codes.txt by hand.

    ARM_NONE_EABI=<prefix> python games/ssd120/notes/build_codes.py [--check]
"""
import os
import struct
import subprocess
import sys
import tempfile

G = os.path.abspath(__file__ + "/../..")
BIN = os.environ.get("ARM_NONE_EABI", "/opt/homebrew/bin/arm-none-eabi-")
BASE = 0x02000000
LIMIT = 0x2000  # the lists of sprites start here


def assemble():
    with tempfile.TemporaryDirectory() as t:
        src = open(f"{G}/caves/inbetween.s").read() + open(f"{G}/caves/step120.s").read()
        open(f"{t}/a.s", "w").write(".syntax unified\n.arm\n.global _start\n_start:\n" + src + "\n")
        subprocess.run([BIN + "as", "-march=armv5te", "-o", f"{t}/a.o", f"{t}/a.s"], check=True)
        subprocess.run([BIN + "ld", "-Ttext", hex(BASE), "-o", f"{t}/a.elf", f"{t}/a.o"], check=True)
        subprocess.run([BIN + "objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin"], check=True)
        nm = subprocess.run([BIN + "nm", f"{t}/a.elf"], check=True, capture_output=True, text=True).stdout
        sym = {l.split()[2]: int(l.split()[0], 16) for l in nm.splitlines() if len(l.split()) == 3}
        return open(f"{t}/a.bin", "rb").read(), sym


def blx(at, to):
    """Thumb BLX to ARM code: two halfwords."""
    off = to - ((at + 4) & ~3)
    assert to % 4 == 0 and -0x400000 <= off < 0x400000
    return [0xF000 | (off >> 12) & 0x7FF, 0xE800 | (off >> 1) & 0x7FE]


NOP = 0x46C0


def bl_arm(at, to):
    """ARM BL to ARM code, as two halfwords."""
    w = 0xEB000000 | (to - at - 8) >> 2 & 0xFFFFFF
    return [w & 0xFFFF, w >> 16]


def hook(at, name, what):
    return at, lambda s: blx(at, s[name]), what


# (address, halfwords from the symbols, what)
PATCHES = [
    (0x02127A08, lambda s: [s["scene"] & 0xFFFF, s["scene"] >> 16], "scene drawing in the vtable -> 4 drawings a step"),
    (0x0201AF76, lambda s: blx(0x0201AF76, s["camera"]), "camera matrix, in between two steps"),
    (0x020242CC, lambda s: blx(0x020242CC, s["object"]), "matrix of an object, in between two steps"),
    (0x02018DB6, lambda s: blx(0x02018DB6, s["sprite"]) + [NOP] * 4, "sprite in the scene: position from that matrix"),
    (0x0202F3E4, lambda s: blx(0x0202F3E4, s["bone"]) + [NOP], "bone matrix, in between two steps"),
    (0x02031648, lambda s: bl_arm(0x02031648, s["texture"]), "textures that slide, in between two steps"),
    hook(0x020382E0, "layer", "layer of tiles: position in between"),
    hook(0x02038448, "layera", "its opacity"),
    hook(0x020384E4, "layert", "fraction of a pixel of its position"),
    hook(0x02038508, "layerz", "its zoom"),
    hook(0x02038732, "layerend", "its position back"),
    hook(0x02011DB6, "sprdraw", "sprites of both screens: which entries belong to which"),
    hook(0x0200846C, "fade", "fades, lower screen"),
    hook(0x02008476, "fade", "fades, upper screen"),
    hook(0x0200848C, "fadeget", "level of a fade"),
    hook(0x02008494, "fadeget", "level of a fade"),
    (0x02136D1C, lambda s: [s["mapstep"] & 0xFFFF, s["mapstep"] >> 16], "update of the map in its vtable -> quarters of a step"),
    hook(0x0201428A, "blend", "blend between two animations"),
    hook(0x020A6898, "apply", "movement of a character"),
    hook(0x020DCBFC, "demo", "the demos of the abilities menu: whole steps"),
    hook(0x020DC708, "demo", "the same, their first step"),
    hook(0x020AD784, "other", "speed of the body that pushes"),
    hook(0x020AD4EA, "belt", "how much the floor drags a character (conveyor belts)"),
    hook(0x020A7200, "turn", "turn of a character"),
    *(hook(a, "ramp", "ramps of the camera") for a in (0x020C64DE, 0x020C64E8, 0x020C64F2)),
    hook(0x020C6434, "shake", "shaking of the camera, once a step"),
    hook(0x020C64CC, "camwait", "countdown of the camera"),
    hook(0x02060FDC, "aim", "where the camera looks from Spider-Man: decided once a step"),
    hook(0x02061058, "aimend", "the same, its real values back"),
    hook(0x020A6886, "thrown", "speed of a body thrown = 4 x what it moved"),
    hook(0x020A5278, "tick", "states of a character"),
    hook(0x020AB9BA, "parts", "its parts, once a step"),
    hook(0x0209929E, "age", "age of a button, in steps"),
    hook(0x0209937C, "held", "time held, in steps"),
    hook(0x020993D0, "dirup", "time in a direction, in steps"),
    hook(0x020993EA, "dirdown", "time in a direction, in steps"),
    hook(0x020ABA08, "total", "time of the states, in steps"),
    hook(0x020ABA12, "listen", "what each part of a character does once a step"),
    hook(0x020ABBE4, "listen", "and after it"),
    hook(0x020A5724, "freeze", "pause of a hit, in steps"),
    hook(0x020ABA34, "intime", "time in this state, in steps"),
    hook(0x020ABA54, "bytime", "what a state does with its time, once a step"),
    hook(0x020ABFBE, "trans", "a change of state starts a step"),
    hook(0x0200999C, "present", "sound and 2D once a step"),
    hook(0x020099C6, "limit", "limiter: one refresh for a quarter of a step"),
    hook(0x02009A3E, "count", "step counter once a step"),
    hook(0x020EFA20, "menus", "menus and lower screen once a step"),
    hook(0x020F2BE0, "clock", "time played, in steps"),
    hook(0x020CF32E, "voices", "voices once a step"),
]


def main():
    rom = None
    import ndspy.rom
    import json
    rom = ndspy.rom.NintendoDSRom.fromFile(os.path.join(G, "../..", json.load(open(f"{G}/game.json"))["rom"]))
    arm9 = rom.loadArm9().save(compress=False)
    code, sym = assemble()
    assert len(code) <= LIMIT, hex(len(code))
    code += b"\0" * (-len(code) % 4)
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by notes/build_codes.py from caves/inbetween.s and its patch list: edit those, then rebuild.",
           "", "## Real in-between pictures (the game draws each step 4 times)"]
    names = {a: n for n, a in sym.items() if a >= BASE and a < BASE + LIMIT and not n.startswith("_")}
    for i in range(0, len(code), 4):
        a = BASE + i
        out.append(f"{a:08X} {struct.unpack_from('<I', code, i)[0]:08X}" + (f"   # {names[a]}" if a in names else ""))
    out += ["", "## Hooks in the game's drawing"]
    for at, f, what in PATCHES:
        h = f(sym)
        words = {}
        for i, v in enumerate(h):
            x = at + 2 * i
            w = x & ~3
            words.setdefault(w, bytearray(arm9[w - 0x02004000:w - 0x02004000 + 4]))
            struct.pack_into("<H", words[w], x - w, v)
        for w, b in sorted(words.items()):
            out.append(f"{w:08X} {struct.unpack('<I', b)[0]:08X}   # {what}")
    text = "\n".join(out) + "\n"
    path = f"{G}/codes.txt"
    if "--check" in sys.argv:
        print("same" if open(path).read() == text else "DIFFERENT")
        return
    open(path, "w").write(text)
    print(f"{len(code)} bytes of code, {sum(1 for l in out if l and l[0] == '0')} codes")


main()
