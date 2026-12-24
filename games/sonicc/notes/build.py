"""Assemble the caves and write games/sonicc/codes.txt.

    .venv/bin/python games/sonicc/notes/build.py [out.txt]      # default: games/sonicc/codes.txt
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import BIN, assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games", "sonicc", "caves")

# (file, address, thumb, {hook address: (label or None, instructions of the hook)}, title, notes)
PARTS = [
    ("refresh.s", 0x023DB000, True, [(0x020D9704, "bl {ASK}", "OS_WaitVBlankIntr: movs r0,#1 / adds r1,r0,#0")],
     "120 fps in WideMelon 120 (cave source: caves/refresh.s). The game has no frame limiter: it waits one\n"
     "## VBlank per step and moves by the real time between steps, so every step asks WideMelon 120 for a\n"
     "## 120 Hz display (register 0x04FFFA80 = 2; 60 while wireless is on). Other emulators ignore it."),
    ("video.s", 0x023DB040, False, [(0x020C7B44, "bl {WAIT}", "video player: ldr r0,[r5,#0xf8]")],
     "Fix for the game's own hang in videos with a fast ARM9 (caves/video.s): wait for the card before\n"
     "## reading the size of the next packet."),
    ("clock.s", 0x023DB060, True,
     [(0x02003F00, "bl {COUNT}", "step counter: ldr r0,[r4,#4] / adds r0,#1"),
      (0x02003F04, "nop; adds r0,r4,#0", "its str r0,[r4,#4] is done in the cave"),
      (0x02003F1C, "bl {SINCE}", "ldr r2,[r4,#0x28] / ldr r0,[r4,#0x2c]"),
      (0x02003F4C, "bl {GIVE}", "ldr r1,[r4,#0x34] / ldr r0,[r4,#0x30]")],
     "The game's clock (caves/clock.s): steps are counted at the pace of the original (POW moves, victory)\n"
     "## and the ms of two half steps add up to the ms of the original's step."),
    ("steps.s", 0x023DB100, True,
     [(0x0203C790, "bl {WIN}", "victory: ldr r0,[r4,r0] / cmp r0,#0"),
      (0x0203CC80, "bl {DOWN}", "its last countdown: ldr r0,=0x1548 / ldr r0,[r4,r0]"),
      (0x0209B8E8, "bl {TITLE}", "title menu: adds r5,r0,#0 / adds r1,r5,#0"),
      (0x020C3D00, "bl {FADE}", "fades: adds r4,r0,#0 / ldr r0,[r4,#0x1c]")],
     "Things that count steps (caves/steps.s): the victory sequence, the title menu's waits and the fades."),
    ("anim.s", 0x023DB160, True, [(0x0205A3F8, "bl {PART}", "end of the animation step: add sp,#0x1c / pop {r4-r7,pc}"),
      (0x020CF998, "bl {TEXA}", "texture animation: lsrs r1,r1,#0x10 / asrs r2,r2,#0xc"),
      (0x020CF9A4, "bl {TEXB}", "its end: ldr r0,=0x3FFFFFFF / ands r1,r0")],
     "Characters and sliding textures move between their animation's own frames (caves/anim.s): 30 drawings a second before."),
    ("walk.s", 0x023DB280, True,
     [(0x020348CC, "bl {WALK}", "adds r1,r6,#0 / half of bl 0x02034B08"),
      (0x020348D0, "adds r0,r5,#0; adds r0,r5,#0", "the other half / adds r0,r5,#0")],
     "Walking (caves/walk.s): the original's step, drawn in two parts, so walls do not shake the character."),
]


def symbols(addr, src):
    with tempfile.TemporaryDirectory() as d:
        s, o, e = (os.path.join(d, n) for n in ("p.s", "p.o", "p.elf"))
        open(s, "w").write(".syntax unified\n.arm\n.global _start\n_start:\n" + src + "\n")
        subprocess.run([BIN + "as", "-mcpu=arm946e-s", "-o", o, s], check=True)
        subprocess.run([BIN + "ld", "-Ttext=0x%08X" % addr, "-e", "_start", "-o", e, o], check=True)
        out = subprocess.run([BIN + "nm", e], check=True, capture_output=True, text=True).stdout
    return {ln.split()[2]: int(ln.split()[0], 16) for ln in out.splitlines() if len(ln.split()) == 3}


def main():
    out = ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
           "# Written by notes/build.py from caves/*.s: change those, not this file.",
           "# The XML is built from here with  tools/codes.py xml games/<game>", ""]
    end = 0
    for name, addr, thumb, hooks, title in PARTS:
        src = re.sub(r"@.*", "", open(os.path.join(CAVES, name)).read()).replace(";", "\n")
        src = re.sub(r"^\.org.*$", "", src, flags=re.M)
        if addr < end:
            raise SystemExit("%s overlaps the cave before it (ends at %08X)" % (name, end))
        sym, code = symbols(addr, src), assemble(addr, src)
        end = code[-1][0] + 4
        out += ["## " + title, "# Cave %08X-%08X" % (addr, end - 1)] + ["%08X %08X" % w for w in code]
        for at, ins, note in hooks:
            text = (".thumb\n" if thumb else "") + ins.format(**{k: hex(v) for k, v in sym.items()})
            out += ["# " + note + "  ->  " + re.sub(r"\{(\w+)\}", r"\1", ins)] + ["%08X %08X" % w for w in assemble(at, text)]
        out.append("")
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "games", "sonicc", "codes.txt")
    open(path, "w").write("\n".join(out))
    print(sum(1 for x in out if x and x[0] not in "#"), "codes, last cave ends at %08X" % end)


if __name__ == "__main__":
    main()
