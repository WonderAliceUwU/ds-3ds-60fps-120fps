"""Build the Explorers of Sky 120 fps codes from caves/*.c, caves/*.s and the patch sites below.

    .venv/bin/python games/eos120/notes/build_codes.py            # writes games/eos120/codes.txt
    .venv/bin/python games/eos120/notes/build_codes.py --check    # compare with codes.txt, write nothing
    .venv/bin/python games/eos120/notes/build_codes.py --labels   # addresses of the caves

Needs clang and the GNU ARM binutils. The caves live in memory the game never uses (GAME.md, memory map).
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games/eos120/caves")
BASE, DATA, END = 0x023A8000, 0x023AA000, 0x023B8000
GUARD = (0x02003710, 0xE2800A03)          # an instruction of the VBlank handler that no code changes
SITES = [(0x02003704, "b {VBL}", "VBlank interrupt"),
         (0x02003754, "b {LINE0}", "line 0 interrupt: buttons and the start of a step"),
         (0x0200350C, "bl {FRAME}", "the step (was blx r10)"),
         (0x0200B364, "bl {scroll}", "scroll of a background (was str r1, [r0])"),
         (0x0200B66C, "bl {sprites}", "sprites to OAM (was bl memcpy)"),
         (0x0201DE00, "bl {draw}", "3D list (was bl 0x0201E5B0)")]
WBASE, WDATA, WEND = 0x023B9000, 0x023BA000, 0x023BA100
# (guard, [(address, instruction, what it does)]). An overlay's changes go in only while it is loaded.
WSITES = [
    (GUARD, [(0x02003744, "bl {wide_vblank}", "VBlank interrupt (was bl 0x020082E0)"),
             (0x0201B9B0, "mvn r1, #111", "sprites are left out beyond x = -112 (was -64)"),
             (0x0201B9BC, "cmp r0, #300", "... and 300 (was 256)"),
             (0x0201F07C, "bl {FADE}", "plain rectangles as wide as the screen (was ldrh r1, [r4, #4])")]),
    # An overlay is loaded over another from its first word to its last, in a few tenths of a second. So the word that tells which
    # one is there has to be BELOW those that change, and near: above, the codes write into the new one while it comes in.
    ((0x022EF2D0, 0xE12FFF1E), [(0x022EF2D4, "b {wide_camera}", "its camera (was ldr r3, [r2])"),
                                (0x022EFAD4, "bl {wide_map}", "the map of the ground (was blx r1)")]),
    ((0x022F2B5C, 0xE59F93A8), [
        # Skies and haze: pictures of 256 x 256, put away at 300 when they leave the screen.
        (0x022F2B60, "rsb r6, r0, #864", "clouds: leave at x = -316 (was -256)"),
        (0x022F2CA8, "bl {SKY}", "sky: its columns go round (was sub r1, r3, r1)"),
        *[(a, "mvn r4, #316", "... leave at x = -317 (was -256)") for a in (0x022F2C70, 0x022F2DC4)],
        *[(a, "cmp r0, #300", "... and at 300 (was 256)") for a in (0x022F2BB8, 0x022F2CE0, 0x022F2E34)],
        *[(a, "mov r0, #320", "... to 320 (was 300)") for a in (0x022F2BC8, 0x022F2CF0, 0x022F2E44)]]),
    ((0x022E31D4, 0xAA000003), [(0x022E31D8, "mov r0, #300", "column that comes in at the right (was 255)"),
                                (0x022E31EC, "mvn r0, #47", "... at the left (was 0)"),
                                (0x022E31F0, "mov r1, #0", "(was mov r1, r0)"),
                                (0x022E3208, "mvn r0, #47", "row that comes in below: from there (was 0)"),
                                (0x022E321C, "mvn r0, #47", "... above"),
                                (0x022E3220, "mov r1, #0", "(was mov r1, r0)")]),
    ((0x022ED270, 0xE1CD35B6), [
        *[(a, "bl {FILL}", "the dark: a piece from side to side") for a in (0x022ED274, 0x022ED2AC, 0x022ED4A0, 0x022ED504)],
        *[(a, "bl {FILLL}", "the dark: the left piece") for a in (0x022ED2E0, 0x022ED570)],
        (0x022ED2EC, "mov r1, #304", "the dark: the right piece (was 256)"),
        (0x022ED528, "cmn r5, #48", "... the left one is there up to this (was 0)"),
        (0x022ED584, "rsb r1, r7, #304", "... the right one (was 256)"),
        *[(a, "mvn " + r + ", #79", "... its corners, from (was -32)") for a, r in
          ((0x022ED5EC, "r0"), (0x022ED668, "r1"), (0x022ED6EC, "r2"), (0x022ED76C, "r2"))],
        *[(a, "cmp " + r + ", #304", "... and up to (was 288)") for a, r in
          ((0x022ED5FC, "r5"), (0x022ED680, "r2"), (0x022ED700, "r5"), (0x022ED788, "r5"))]]),
    ((0x02336F7C, 0xE59F1190), [(0x02336F80, "bl {DCOL}", "dungeon map: first column"),
                                (0x023370EC, "cmp r0, #45", "... and how many (was 33)"),
                                (0x023373FC, "cmp r0, #45", "a row's tiles (was 33)"),
                                (0x02337484, "bl {DCOL2}", "the squares marked on the floor: first column"),
                                (0x02337764, "cmp r0, #45", "... and how many (was 33)")]),
    ((0x02338B6C, 0xE5C0102F), [(0x02338B70, "bl {HAZE}", "weather: a column more at each side (was bl 0x0201F2A0)")])]
LINK = """SECTIONS {
  . = %#x; .text : { *hooks.o(.text) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); CODEEND = .; }
  . = %#x; .bss (NOLOAD) : { *(.bss.D) *(.bss .bss.*) *(COMMON) . = ALIGN(4); BUFEND = .; }
  .data : { *(.data .data.*) }
  /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) }
}"""


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout


def caves(base, data, end, hooks, files):
    with tempfile.TemporaryDirectory() as t:
        run("arm-none-eabi-as", "-mcpu=arm946e-s", f"{CAVES}/{hooks}", "-o", f"{t}/hooks.o")
        objs = [f"{t}/hooks.o"]
        for f in files:
            objs.append(f"{t}/{f}.o")
            run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-O2", "-ffreestanding", "-fomit-frame-pointer",
                "-fno-builtin", "-fno-unroll-loops", "-fno-vectorize", "-fno-jump-tables", "-fdata-sections", "-Wall", "-c",
                f"{CAVES}/{f}", "-o", objs[-1])
        open(f"{t}/ld", "w").write(LINK % (base, data))
        run("arm-none-eabi-ld", "--no-warn-execstack", "-T", f"{t}/ld", "-o", f"{t}/a.elf", *objs)
        run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin")
        names = {q[2]: int(q[0], 16) for q in (x.split() for x in run("arm-none-eabi-nm", f"{t}/a.elf").splitlines())
                 if len(q) == 3 and q[2][0] != "$"}
        b = open(f"{t}/a.bin", "rb").read()
    if names["CODEEND"] > data or names["BUFEND"] > end:
        raise SystemExit(f"does not fit: code to {names['CODEEND']:08X}, data to {names['BUFEND']:08X}")
    return [(base + i, int.from_bytes(b[i:i + 4], "little")) for i in range(0, len(b), 4)], names


def section(title, words, guard):
    g = f"5{guard[0]:07X} {guard[1]:08X}"
    code = [f"{a:08X} {v:08X}" for a, v in words]
    out = ["", title]
    for i in range(0, len(code), 16):
        out += [g] + code[i:i + 16] + ["D2000000 00000000"]
    return out


def sites(title, guard, ss, names):
    out = ["", title, f"5{guard[0]:07X} {guard[1]:08X}"]
    for a, t, why in ss:
        if not (guard == GUARD or guard[0] < a < guard[0] + 0x1000):
            raise SystemExit(f"{a:08X}: its guard has to be below and near")
        w = assemble(a, t.format(**{k: hex(v) for k, v in names.items()}))[0][1]
        out.append(f"{a:08X} {w:08X}   # {why}")
    return out + ["D2000000 00000000"]


HEAD = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
        "# Generated by games/eos120/notes/build_codes.py from games/eos120/caves: edit those and rerun."]


def build():
    words, names = caves(BASE, DATA, END, "hooks.s", ["frame.c"])
    out = HEAD + section("## 120 pictures a second (caves/frame.c, caves/hooks.s)", words, GUARD)
    out += sites("## The game's calls to it", GUARD, SITES, names)
    w2, n2 = caves(WBASE, WDATA, WEND, "widehooks.s", ["wide.c"])
    wide = HEAD + section("## Widescreen, with the scene on the upper screen (caves/wide.c, caves/widehooks.s)", w2, GUARD)
    for (g, ss), t in zip(WSITES, ("always in memory", "overlay 11, map of the ground", "overlay 11, skies",
                                 "overlay 29, new columns and rows", "overlay 29, the dark", "overlay 29, its map", "overlay 29, weather")):
        wide += sites(f"## The game's calls to it: {t}", g, ss, n2)
    return {"eos120": "\n".join(out) + "\n", "eos120wide": "\n".join(wide) + "\n"}, dict(names, **{"W_" + k: v for k, v in n2.items()})


if __name__ == "__main__":
    txt, labels = build()
    path = {g: os.path.join(ROOT, f"games/{g}/codes.txt") for g in txt}
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in sorted(labels.items(), key=lambda x: x[1])))
    elif "--check" in sys.argv:
        same = all(open(path[g]).read() == t for g, t in txt.items())
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        for g, t in txt.items():
            os.makedirs(os.path.dirname(path[g]), exist_ok=True)
            open(path[g], "w").write(t)
            print(g, len([x for x in t.splitlines() if x and x[0] != "#"]), "lines")
        print(f"code to {labels['CODEEND']:08X} / {labels['W_CODEEND']:08X}, data to {labels['BUFEND']:08X} / {labels['W_BUFEND']:08X}")
