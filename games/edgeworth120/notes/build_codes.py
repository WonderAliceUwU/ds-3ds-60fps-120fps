"""Build the 120 fps codes of Ace Attorney Investigations from caves/ and the patch sites below.

    .venv/bin/python games/edgeworth120/notes/build_codes.py            # writes games/edgeworth120/codes.txt
    .venv/bin/python games/edgeworth120/notes/build_codes.py --check    # compare with codes.txt, write nothing
    .venv/bin/python games/edgeworth120/notes/build_codes.py --labels   # addresses of the caves

Needs clang and the GNU ARM binutils. Where things live (GAME.md, memory map):
    0x02000000-0x02000800  the secure area of the ROM, which this game never runs or reads but for two functions: loader and one piece
    0x01FF9400-0x02000000  ITCM that the game leaves free: code and data
"""
import hashlib
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games/edgeworth120/caves")
CODES = os.path.join(ROOT, "games/edgeworth120/codes.txt")
LOADER, STAGE = 0x02000000, 0x02000360
BASE, DATA, END = 0x01FF9400, 0x01FFB800, 0x02000000
GUARD = (0x0201D4AC, 0xE59F0024)          # an instruction of the VBlank handler that no code changes
SITES = [(0x0201D090, "bl {render}", "the 3D list (was bl 0x0202223C)"), (0x0201D168, "bl {render}", "... from the loop of the waits"),
         (0x020222CC, "bl {models}", "its models"), (0x020222D0, "bl {reset}", "it is emptied"),
         *[(a, "bl {sprites}", "sprites of a screen (was bl 0x02020220)") for a in (0x0201D0A0, 0x0201D0A8, 0x0201D170, 0x0201D178)],
         *[(a, "bl {after}", "after the VBlank (was bl 0x02019410)") for a in (0x0201D0E0, 0x0201D108, 0x0201D1F0)],
         *[(a, "b {SCROLL}", "scroll of a layer (was str r1, [r0])") for a in
           (0x0202F28C, 0x0202F2B4, 0x0202F2DC, 0x0202F304, 0x0202F32C, 0x0202F354, 0x0202F37C)],
         (0x0203C1F4, "b {BLEND}", "mix of two layers (was str r1, [r0])"),
         (0x0202A2A4, "bl {WINH}", "edge of the scene (was strh r0, [r2, #64])"),
         (0x0205E22C, "bl {WINV}", "edge of the lower screen's panel (was strh r0, [r1, #4])"),
         (0x02020368, "b {OAMH}", "a sprite is asked for (was push {{r4-r9, sl, fp, lr}})"),
         (0x020205E4, "b {OAMR}", "... turned or scaled (was push {{r3-r9, sl, fp, lr}})"),
         *[(a, "bl {ADD}", "a 3D object is asked for (was bl 0x01FF8128)") for a in (0x02022414, 0x02022920)],
         *[(a, "bl {ADDR}", "... turned or scaled (was bl 0x01FF8828)") for a in (0x0202246C, 0x02022978)],
         (0x020224C0, "bl {ADDS}", "... shadows (was bl 0x01FF8828)"),
         (0x0202234C, "bl {ADDQ}", "... rectangles (was bl 0x01FF85DC)"),
         (0x0201A678, ".word {D} + 4", "the counter of VBlanks that seeds the random numbers: 60 a second")]
LINK = """SECTIONS {
  . = %#x; .text : { *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); CODEEND = .; }
  . = %#x; .bss (NOLOAD) : { *(.bss .bss.*) *(COMMON) . = ALIGN(4); BUFEND = .; }
  .data : { *(.data .data.*) }
  /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) }
}"""


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr)
    return r.stdout


def link(t, base, data, objs):
    open(f"{t}/ld", "w").write(LINK % (base, data))
    run("arm-none-eabi-ld", "--no-warn-execstack", "-T", f"{t}/ld", "-o", f"{t}/a.elf", *objs)
    run("arm-none-eabi-objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin")
    names = {q[2]: int(q[0], 16) for q in (x.split() for x in run("arm-none-eabi-nm", f"{t}/a.elf").splitlines())
             if len(q) == 3 and q[2][0] != "$"}
    return open(f"{t}/a.bin", "rb").read(), names


def block(at, b):
    """Plain writes: codes.py makes block writes of them when it delivers."""
    b += bytes(-len(b) % 4)
    return [f"{at + i:08X} {int.from_bytes(b[i:i + 4], 'little'):08X}" for i in range(0, len(b), 4)]


def build():
    with tempfile.TemporaryDirectory() as t:
        run("arm-none-eabi-as", "-mcpu=arm946e-s", f"{CAVES}/hooks.s", "-o", f"{t}/hooks.o")
        run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-O2", "-ffreestanding", "-fomit-frame-pointer", "-fno-builtin",
            "-fno-unroll-loops", "-fno-vectorize", "-fno-slp-vectorize", "-fno-jump-tables", "-Wall", "-c", f"{CAVES}/frame.c", "-o", f"{t}/frame.o")
        code, names = link(t, BASE, DATA, [f"{t}/hooks.o", f"{t}/frame.o"])
        if names["CODEEND"] > DATA or names["BUFEND"] > END:
            raise SystemExit(f"does not fit: code to {names['CODEEND']:08X}, data to {names['BUFEND']:08X}")
        pieces = [code[i:i + 1024] for i in range(0, len(code), 1024)]
        tag = int.from_bytes(hashlib.md5(code).digest()[:4], "little") & 0x0FFFFF00 | 0x50000000      # another version is another number
        run("arm-none-eabi-as", "-mcpu=arm946e-s", "--defsym", f"STAGE={STAGE}", "--defsym", f"TOTAL={len(pieces)}", "--defsym", f"TAG={tag}",
            "--defsym", f"BASE={BASE}", "--defsym", f"vblank={names['vblank']}", f"{CAVES}/loader.s", "-o", f"{t}/loader.o")
        loader, n2 = link(t, LOADER, 0x02000220, [f"{t}/loader.o"])
        if len(loader) > 0x220:
            raise SystemExit("the loader does not fit")
    names.update(VBL=n2["VBL"], PART=n2["PART"])
    part, first = n2["PART"], int.from_bytes(loader[:4], "little")
    g = [f"5{GUARD[0]:07X} {GUARD[1]:08X}"]
    loader = loader[:part - LOADER] + tag.to_bytes(4, "little") + loader[part - LOADER + 4:]
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Generated by games/edgeworth120/notes/build_codes.py from games/edgeworth120/caves: edit those and rerun.",
           "", "## Loader (caves/loader.s), once: while its place is not this version's"]
    vb = assemble(0x0201D4A8, f"b {names['VBL']:#x}")[0][1]
    ltag = LOADER + loader.index(tag.to_bytes(4, "little"), part - LOADER + 4)      # TAG in its pool: the version
    out += g + [f"6{ltag:07X} {tag:08X}"] + block(LOADER, loader) + ["D2000000 00000000"]
    out += g + [f"0{0x0201D4A8:07X} {vb:08X}   # VBlank interrupt (was push {{r3, lr}})", "D2000000 00000000"]
    for i, p in enumerate(pieces):
        out += ["", f"## Piece {i + 1} of {len(pieces)} of caves/frame.c and caves/hooks.s, on its way to ITCM"]
        out += [f"5{part:07X} {tag + i:08X}"] + block(STAGE, (tag + i).to_bytes(4, "little") + p) + ["D2000000 00000000"]
    out += ["", "## The game's calls to it, when all of it is in place", f"5{part:07X} {tag + len(pieces):08X}"]
    for a, text, why in SITES:
        w = assemble(a, text.format(**{k: hex(v) for k, v in names.items()}))[0][1]
        out.append(f"{a:08X} {w:08X}   # {why.replace('{{', '{').replace('}}', '}')}")
    out += ["D2000000 00000000"]
    return "\n".join(out) + "\n", names


if __name__ == "__main__":
    txt, labels = build()
    if "--labels" in sys.argv:
        print("\n".join(f"{v:08X} {k}" for k, v in sorted(labels.items(), key=lambda x: x[1])))
    elif "--check" in sys.argv:
        same = open(CODES).read() == txt
        print("identical" if same else "DIFFERENT")
        sys.exit(not same)
    else:
        open(CODES, "w").write(txt)
        print(len([x for x in txt.splitlines() if x and x[0] != "#"]), "lines; code to", f"{labels['CODEEND']:08X}, data to {labels['BUFEND']:08X}")
