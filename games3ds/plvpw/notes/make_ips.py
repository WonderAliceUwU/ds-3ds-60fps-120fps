"""Build the exefs/code.ips of the Professor Layton vs. Phoenix Wright (USA) 120 fps patch.

    .venv/bin/python games3ds/plvpw/notes/make_ips.py OUT.ips [--code out/pl/code.bin]

The engine (Level-5, `lxp`). The main loop (0x2DABE4) does, for each step: update (0x2DFF70), draw (0x2DC920, 0x2DC7AC), flip (0x2DBD58). A step lasts
`interval` refreshes (byte at game+0x919: 1 = 60 a second, 2 = 30). The update has two halves:
  1. input, the scripts and the native code of the place (0x2E1D20): once per step, counting steps in whole numbers;
  2. the managers (from 0x2E03D0): everything that moves (3D models, cameras, layouts, text, effects, fades) goes on by a time in floating point (+0x1514).
The patch keeps 1 as it is and cuts 2 into pieces of half a refresh of 60 Hz, with a picture after each: 2 pictures per step in the places at 60 and 4 in the
ones at 30. After the last piece everything is where the original has it, and that picture comes in the same refresh as in the original.

  VBLANK   the game's own refresh counter goes on counting 60 a second (at 120 Hz every second refresh is not shown to it); a display at 60 Hz
           is noticed and gets the original behaviour.
  FRAME    instead of the update in the main loop.
  SPLIT    in the update, between 1 and 2: gives the first piece only.
  SCRIPT   scripts that belong to an object run inside 2: only in the first piece, with the time of the whole step.
  RANDOM   shakes ask for random numbers each time a manager runs: every piece of a step gets the ones of the first piece, so a shake keeps its place
           for the step and the game's random numbers are the original's.
  MOVIE    movies count whole refreshes: only in the first piece.
"""
import argparse
import os
import struct
import subprocess
import tempfile

BIN = os.environ.get("ARM_NONE_EABI", "/opt/homebrew/bin/arm-none-eabi-")
CODE_BASE = 0x100000
SECTIONS = {".main": (0x329A88, 0x32A000)}  # end of the last page of .text

SRC = """
.equ GAME,   0x377028
.equ VARS,   0x3c7d00   @ end of the last page of .bss
.equ vREAL,  0          @ refreshes of the display
.equ vANY,   4          @ tick of the last refresh
.equ vSEEN,  8          @ tick of the last one the game was told of
.equ vFAST,  12         @ 0-8: 4 or more = the display is at 120 Hz
.equ vSUB,   16         @ 1 = in a piece that is not the first
.equ vFULL,  20         @ time of the whole step
.equ vSTART, 24         @ vREAL when the last step was shown
.equ vLEFT,  28         @ half refreshes still to do in this step
.equ vRAND0, 32         @ random numbers (4 words) before the first piece
.equ vRAND1, 48         @ and after it
.equ RAND,   0x38cc00
.equ FRAME60, 4481136   @ ticks in a refresh of 60 Hz

.section .main, "ax"
@ r0 = tick (low), r4 = game. Instead of the routine that counts a refresh (0x2F397C)
vblank:
  ldr r2, =VARS
  ldr r3, [r2, #vREAL]
  add r3, r3, #1
  str r3, [r2, #vREAL]
  ldr r3, [r2, #vANY]
  str r0, [r2, #vANY]
  sub r3, r0, r3
  ldr r1, =FRAME60*3/4
  cmp r3, r1
  ldr r3, [r2, #vFAST]
  addlo r3, r3, #1
  subhs r3, r3, #1
  cmp r3, #8
  movgt r3, #8
  cmp r3, #0
  movlt r3, #0
  str r3, [r2, #vFAST]
  ldr r3, [r2, #vSEEN]
  sub r3, r0, r3
  cmp r3, r1
  bxlo lr
  str r0, [r2, #vSEEN]
  b 0x2f397c

@ r0 = game, r1 = argument of the update
frame:
  push {r4, r5, r6, r7, r8, lr}
  mov r4, r0
  add r5, r4, #0x1500
  ldr r6, =VARS
  ldrb r2, [r4, #0x919]
  ldr r3, [r6, #vFAST]
  cmp r3, #4
  lslge r2, r2, #1
  movlt r2, #0
  str r2, [r6, #vLEFT]
  movge r3, #1
  movlt r3, #0
  strb r3, [r4, #0x924]     @ the game's own "do not wait for the interval"
  mov r3, #0
  str r3, [r6, #vSUB]
  bl 0x2dff70
  mov r8, r0
  cmp r0, #0
  beq 9f
  ldr r7, =RAND
  ldm r7, {r0, r1, r2, r3}
  add r7, r6, #vRAND1
  stm r7, {r0, r1, r2, r3}
1:ldr r7, [r6, #vLEFT]
  cmp r7, #0
  ble 8f
  @ a picture of what there is, and wait until the display has taken it
  mov r0, r4
  mov r1, #3
  bl 0x2dc920
  mov r0, r4
  mov r1, #3
  bl 0x2dc7ac
  ldr r0, =0x402
  bl 0x24bf9c
  mov r0, r4
  mov r1, #0
  bl 0x176240
  add r0, r4, #0x5c0
  sub r0, r0, #4
  bl 0x2e08ec
  @ the next piece: more than half a refresh if this step is late
  ldrb r2, [r4, #0x919]
  ldr r0, [r6, #vREAL]
  ldr r1, [r6, #vSTART]
  sub r0, r0, r1            @ refreshes since the last step was shown
  rsb r0, r0, r2, lsl #1
  subs r0, r0, #1           @ half refreshes that should be left after the next piece
  movlt r0, #0
  sub r1, r7, #1
  cmp r0, r1
  movgt r0, r1
  str r0, [r6, #vLEFT]
  sub r7, r7, r0
  vmov s0, r7
  vcvt.f32.u32 s0, s0
  vldr s1, half
  vmul.f32 s0, s0, s1
  vstr s0, [r5, #0x14]
  mov r0, #1
  str r0, [r6, #vSUB]
  add r7, r6, #vRAND0
  bl rand
  mov r0, r4
  bl managers
  add r7, r6, #vRAND1
  bl rand
  b 1b
8:ldr r0, [r6, #vFULL]
  str r0, [r5, #0x14]
9:mov r0, #0
  str r0, [r6, #vSUB]
  mov r0, r8
  pop {r4, r5, r6, r7, r8, pc}
half: .float 0.5
rand:
  ldm r7, {r0, r1, r2, r3}
  ldr r7, =RAND
  stm r7, {r0, r1, r2, r3}
  bx lr

@ the second half of the update (from 0x2E03D0) as a routine: its registers and its table of managers
managers:
  push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
  vpush {d8}
  sub sp, sp, #0x8c
  mov r4, r0
  add r8, r4, #0x1400
  add r5, r4, #0x7000
  vldr s16, zero
  mov r10, #0
  adr r0, slots
  add r1, sp, #0x54
1:ldr r2, [r0], #4
  cmp r2, #0
  beq 0x2e03d0
  add r2, r2, r4
  str r2, [r1], #4
  b 1b
zero: .float 0
slots: .word 0x2164, 0x5580, 0x288c, 0x27cc, 0x2760, 0x26f8, 0x2690, 0x2628, 0x2558, 0x24f0, 0xbcc, 0xb38, 0xaac, 0x219c, 0

@ in the update (0x2E0384): scripts and place are done, the managers come now. r0 = game, kept
split:
  ldr r2, =VARS
  add r3, r0, #0x1500
  ldr r1, [r3, #0x14]
  str r1, [r2, #vFULL]
  ldr r1, [r2, #vLEFT]
  subs r1, r1, #1           @ 60 Hz: 0, nothing to cut
  strge r1, [r2, #vLEFT]
  bxle lr
  push {r0, r1, r3}
  ldr r3, =RAND
  ldm r3, {r0, r1, r3, r12}
  add r2, r2, #vRAND0
  stm r2, {r0, r1, r3, r12}
  pop {r0, r1, r3}
  vmov s0, r1
  vcvt.f32.s32 s0, s0
  vldr s1, half
  vmul.f32 s0, s0, s1
  vldr s1, [r3, #0x14]
  vsub.f32 s1, s1, s0
  vstr s1, [r3, #0x14]
  bx lr

@ instead of 0x2EDFA8 at its two callers: r0 = object, s0 = time
script:
  ldr r2, =VARS
  ldr r1, [r2, #vSUB]
  cmp r1, #0
  bxne lr
  ldr r3, =GAME+0x1500
  vldr s1, [r3, #0x14]
  push {r3, lr}
  vpush {s0, s1}
  ldr r1, [r2, #vFULL]
  str r1, [r3, #0x14]
  vldr s0, [r3, #0x14]
  bl 0x2edfa8
  vpop {s0, s1}
  pop {r3, lr}
  vstr s1, [r3, #0x14]
  bx lr

movie:
  ldr r2, =VARS
  ldr r1, [r2, #vSUB]
  cmp r1, #0
  bxne lr
  b 0x2e4d04

@ instead of the flip's 0x2E08EC: the step has been shown
shown:
  ldr r2, =VARS
  ldr r1, [r2, #vREAL]
  str r1, [r2, #vSTART]
  b 0x2e08ec
  .ltorg
"""


def build(src, sections):
    """{section: bytes}, linked at their places"""
    with tempfile.TemporaryDirectory() as d:
        p = lambda n: os.path.join(d, n)
        with open(p("p.s"), "w") as f:
            f.write(".syntax unified\n.arch armv6k\n.fpu vfpv2\n.arm\n.global _start\n_start:\n" + src)
        cmds = [["as", "-o", p("p.o"), p("p.s")],
                ["ld", "-e", "0", "-o", p("p.elf"), p("p.o")] + [f"--section-start={n}={a:#x}" for n, a in sections.items()]]
        cmds += [["objcopy", "-O", "binary", "-j", n, p("p.elf"), p("o" + n)] for n in sections]
        for c in cmds:
            r = subprocess.run([BIN + c[0]] + c[1:], capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(r.stderr)
        return {n: open(p("o" + n), "rb").read() for n in sections}, symbols(p("p.elf"))


def symbols(elf):
    out = subprocess.run([BIN + "nm", elf], capture_output=True, text=True).stdout.split("\n")
    return {x.split()[2]: int(x.split()[0], 16) for x in out if len(x.split()) == 3}


def patches():
    src = "\n".join(x.split("@")[0] if "section" not in x else x for x in SRC.split("\n"))
    code, sym = build(src, {n: a for n, (a, _) in SECTIONS.items()})
    ps = []
    print({n: f"{len(code[n])} of {end - a}" for n, (a, end) in SECTIONS.items()})
    for n, (a, end) in SECTIONS.items():
        assert a + len(code[n]) <= end, f"{n} too long: {len(code[n])} of {end - a}"
        ps.append((a, None, code[n]))
    bl = lambda a, t: struct.pack("<I", 0xEB000000 | (t - a - 8 >> 2) & 0xFFFFFF)
    nop = struct.pack("<I", 0xE320F000)
    call = lambda a, old, new: (a, bl(a, old), bl(a, sym[new]))
    return ps + [(0x180B6C, struct.pack('<I', 0xEEB00A68), struct.pack('<I', 0xEEB00A48)),
                 call(0x2DAC80, 0x2DFF70, "frame"), call(0x2EDE7C, 0x2F397C, "vblank"), (0x2E0384, nop, bl(0x2E0384, sym["split"])),
                 call(0x2E2B64, 0x2EDFA8, "script"), call(0x2E4400, 0x2EDFA8, "script"), call(0x2E04B8, 0x2E4D04, "movie"),
                 call(0x2DBE08, 0x2E08EC, "shown")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--code", help="decompressed code.bin: check the original bytes first")
    a = ap.parse_args()
    ps = patches()
    if a.code:
        code = open(a.code, "rb").read()
        for ad, old, _ in ps:
            assert old is None or code[ad - CODE_BASE:ad - CODE_BASE + len(old)] == old, hex(ad) + " " + code[ad - CODE_BASE:ad - CODE_BASE + 4].hex()
        print("original bytes OK")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(b"PATCH" + b"".join((ad - CODE_BASE).to_bytes(3, "big") + struct.pack(">H", len(d)) + d for ad, _, d in ps) + b"EOF")
    print(a.out, [(hex(x), len(d)) for x, _, d in ps])
