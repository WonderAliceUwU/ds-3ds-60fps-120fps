"""Build the 120 fps (and 60 fps) codes of The Yellow Avenger from caves/ and the patch sites below.

    .venv/bin/python games/spongebob120/notes/build_codes.py            # writes games/spongebob120/codes.txt
    .venv/bin/python games/spongebob120/notes/build_codes.py --check    # compare with codes.txt, write nothing
    .venv/bin/python games/spongebob120/notes/build_codes.py --labels   # addresses of the caves
    With --out FILE: write there.
    With --60 as well: the 60 fps version, games/spongebob60/codes.txt: the same caves for 60 steps (T = 1).

Needs a clang that knows ARM (Apple's does) and the GNU ARM binutils (arm-none-eabi-as, -ld, -objcopy, -nm).
The game gives all the main RAM to its heap once, at start. One code makes the heap end RES bytes sooner: caves and
buffers live there. Everything else waits until the heap has really been made that way (READY).
"""
import os
import re
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

T = 1 if "--60" in sys.argv else 2    # refreshes of the display per VBlank of the game
NAME = "spongebob60" if T == 1 else "spongebob120"
CAVES = os.path.join(ROOT, "games/spongebob120/caves")
TOP = 0x023E0000                    # end of the heap in the original
# RES: what the heap loses, as little as possible: with 0x20000 the trip to Rock Bottom ran out of memory.
# CODEMAX: the code; after it the data, which the codes do not write
RES, CODEMAX = 0x1000, 0xC80
BASE = TOP - RES
MAIN = (0x020B7AE4, 0xE1A01005)     # an instruction of the program next to the heap's site
READY = (0x023FFDA0, BASE)          # start of the free arena once the heap has taken its part
BL = lambda a, to: assemble(a, f"bl {to:#x}")[0][1]
HEAP = [(0x020B7AE0, f"sub r5, r0, #{RES:#x}")]
LIGHT = []                          # in an overlay: (address, what tells that it is loaded), address, code, what the game has there (with FAST)
FAST = []                           # only while the display is at 120 Hz: (address, code, what the game has there)
# TABLE is written by the game itself in every step: codes cannot reach the ITCM and DTCM.
FILES, HOOKS = ["steps.c", "view.c", "sprites.c", "data.c"], "steps.s"         # the game itself at 120 or 60 steps, a picture each
SITES = [(0x020B57B8, "b {PRESENT}"), (0x020B7DE4, "bl {DARK}"), (0x020A4078, "bl {widen}"), (0x0200083C, "bl {STEP}"),
         (0x02083C6C, "bl {WORLD}"), (0x020864AC, "b {turn}"), (0x02085654, "bl {HOPY}"), (0x0208577C, "bl {HOPX}"),
         (0x020C4AE4, "b {SUMS}"), (0x020790C0, "b {LETTERS}"), (0x02060250, "bl {FALL}"), (0x020ABC38, "bl {MS}"),
         (0x0209ADC8, "bl {DROP}"), (0x0209AF54, "bl {DROPPED}"), (0x0209ADD8, "bl {SPLASH}"), (0x0209AB84, "bl {PULL}"),
         (0x0209AC10, "bl {MILK}"), (0x0209AC24, "bl {MILK}"),
         (0x0208C798, "b {TRAIL}"), (0x0208C740, "b {UNTRAIL}"), (0x020043FC, "blne {LESS}"),               # ribbons
         (0x020052D0, "bl {MORE}"), (0x02064620, "bl {LESS}"), (0x0203C028, "bl {LESS}"),                   # player, eyes, boss
         (0x020393FC, "blne {LESS}")]                                                                        # an enemy
TABLE = [(0x027E16A8, "{VB:#x}", 0x01FFF158), (0x01FFB2A0, "b {FORCE}", 0xE5901054)]
WALKS = [(0x0204829C, "bl {WALK}", 0xE3A00044), (0x0204A678, "bl {WALK}", 0xE3A00044)]
if T == 1:                          # a VBlank is 1/60 s, as the game's clock has it
    SITES += [w[:2] for w in WALKS]
    # Chances taken once in each step: with twice the steps, half as likely.
    SITES += [(0x0203BFDC, "mov r1, #120"), (0x0206720C, "mov r1, #120")]                                   # 1 in 60: gongs of a boss, a sound
    LIGHT = [((0x02177D9C, 0xEBFCAE7C), 0x02177DA0, "ands r0, r0, #15")]                                    # 1 in 8: a light, in overlay 47
else:
    FAST = [(0x020A2B18, "mov r3, #0x22", 0xE3A03044), (0x020A2B8C, "mov r2, #0x22", 0xE3A02044),               # clock: seconds per VBlank
            (0x020A2B74, 0x208D, 0x411A), (0x020A2BAC, 0x208D, 0x411A),                                         # and millionths
            (0x0204829C, "bl {WALK}", 0xE3A00044), (0x0204A678, "bl {WALK}", 0xE3A00044),
            # chances taken once in each step, 1 in 60: electric gongs of the Jumbo Shrimp boss, a sound of Plankton's lab
            (0x0203BFDC, "mov r1, #240", 0xE3A0103C), (0x0206720C, "mov r1, #240", 0xE3A0103C)]
    # 1 in 8: a light that flickers, in overlay 47
    LIGHT = [((0x02177D9C, 0xEBFCAE7C), 0x02177DA0, "ands r0, r0, #31", 0xE2100007)]
LD = """SECTIONS {
  . = %#x;
  .text : { *(.text) *(.text.*) *(.rodata .rodata.*) . = ALIGN(4); PATCHES = .; . += %d; CODEEND = .; }
  . = %#x;
  .bss (NOLOAD) : { D = .; . += 0x200; *(.bss .bss.*) *(COMMON) *(.buffers) . = ALIGN(4); BUFEND = .; }
  .data : { *(.data .data.*) }
  /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) }
}"""


def link():
    run = lambda *a: subprocess.run(a, check=True, capture_output=True, text=True).stdout
    with tempfile.TemporaryDirectory() as t:
        objs = []
        for f in FILES:
            objs.append(f"{t}/{f}.o")
            run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-O2", "-ffreestanding", "-fomit-frame-pointer",
                "-fno-builtin", "-fno-unroll-loops", "-fno-vectorize", "-ffunction-sections", "-Wall", "-Wno-unused-function", f"-DT={T}", "-c", f"{CAVES}/{f}", "-o", objs[-1])
        run("arm-none-eabi-as", "-mcpu=arm946e-s", "--defsym", f"T={T}", f"{CAVES}/{HOOKS}", "-o", f"{t}/hooks.o")
        open(f"{t}/ld", "w").write(LD % (BASE, len(TABLE) * 12 + 12, BASE + CODEMAX))
        try:
            run("arm-none-eabi-ld", "--gc-sections", *[f"-u{x}" for _, t, *_ in SITES + TABLE + FAST for x in re.findall(r"\{(\w+)", str(t))], "-T", f"{t}/ld", "-o", f"{t}/all.elf", f"{t}/hooks.o", *objs)
        except subprocess.CalledProcessError as e:
            raise SystemExit(e.stderr)
        run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", f"{t}/all.elf", f"{t}/all.bin")
        labels = {}
        for l in run("arm-none-eabi-nm", f"{t}/all.elf").splitlines():
            q = l.split()
            if len(q) == 3 and not q[2].startswith("$"):
                labels[q[2]] = int(q[0], 16)
        b = open(f"{t}/all.bin", "rb").read()
    return list(struct.unpack(f"<{len(b) // 4}I", b)), labels


def build():
    words, c = link()
    if c["CODEEND"] > BASE + CODEMAX or c["BUFEND"] > TOP:
        raise SystemExit(f"does not fit: code to {c['CODEEND']:08X}, data to {c['BUFEND']:08X}")
    words += [0] * ((c["CODEEND"] - BASE) // 4 - len(words))
    enc = lambda a, t: int(t.format(**c), 16) if t.startswith("{") else assemble(a, re.sub(r"\{(\w+)\}", lambda m: hex(c[m[1]]), t))[0][1]
    at = (c["PATCHES"] - BASE) // 4
    for a, t, was in TABLE:
        words[at:at + 3] = [a, was, enc(a, t)]
        at += 3
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by games/spongebob120/notes/build_codes.py" + (" --60" if T == 1 else "") + " from games/spongebob120/caves: edit those and rerun."]

    def group(g, code, n=16):                                   # 18 lines with the guard once packed: one part of the XML
        for i in range(0, len(code), n):
            out.extend([f"5{g[0]:07X} {g[1]:08X}"] + code[i:i + n] + ["D2000000 00000000"])

    lines = lambda sites: [f"{a:08X} {enc(a, t):08X}" for a, t in sites]
    out += ["", "## The heap ends sooner, to make room for the code below"]
    group(MAIN, lines(HEAP))
    out += ["", "## The code (caves/)"]
    group(READY, [f"{BASE + i * 4:08X} {w:08X}" for i, w in enumerate(words)], 30)
    out += ["", "## Calls to the code above"]
    group(READY, lines(SITES))
    if LIGHT and not FAST:
        out += ["", "## Code that is loaded only in some areas"]
        for g, a, t in LIGHT:
            out += [f"5{READY[0]:07X} {READY[1]:08X}", f"5{g[0]:07X} {g[1]:08X}", f"{a:08X} {enc(a, t):08X}", "D2000000 00000000"]
    if FAST:
        val = lambda a, t: t if isinstance(t, int) else enc(a, t)
        out += ["", "## Time per VBlank and chances per step, by the rate of the display"]
        for hz in (2, 0):                                       # D.hz, once the code above runs
            out += [f"5{READY[0]:07X} {READY[1]:08X}", f"5{c['D']:07X} {hz:08X}"]
            out += [f"{a:08X} {val(a, t) if hz else was:08X}" for a, t, was in FAST] + ["D2000000 00000000"]
            for g, a, t, was in LIGHT:
                out += [f"5{READY[0]:07X} {READY[1]:08X}", f"5{c['D']:07X} {hz:08X}", f"5{g[0]:07X} {g[1]:08X}", f"{a:08X} {val(a, t) if hz else was:08X}", "D2000000 00000000"]
    return "\n".join(out) + "\n", c


if __name__ == "__main__":
    txt, labels = build()
    path = os.path.join(ROOT, f"games/{NAME}/codes.txt")
    if "--out" in sys.argv:
        path = sys.argv[sys.argv.index("--out") + 1]
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in sorted(labels.items(), key=lambda x: x[1])))
    elif "--check" in sys.argv:
        same = open(path).read() == txt
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        open(path, "w").write(txt)
        print(f"{sum(l[:1] not in '#' and bool(l) for l in txt.splitlines())} lines; code to {labels['CODEEND']:08X}, data to {labels['BUFEND']:08X}")
