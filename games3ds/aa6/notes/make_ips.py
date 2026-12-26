"""Build the exefs/code.ips of the Spirit of Justice (USA) 120 fps patch.

    ARM_NONE_EABI=/path/to/arm-none-eabi- python games3ds/aa6/notes/make_ips.py OUT.ips [--max 120] [--code out/aa6/code.bin]

1. Limiter. The game's sMain constructor (0x2A181C) writes 30.0 (literal 0x2A20E0) in mFps (+0x2C, the unit of the delta
   time) and in mMaxFps (+0x30, the limiter). mFps stays, mMaxFps becomes 120. The three instructions before it are the
   remains of a removed debug call, so there is room for a second value without a cave.
2. Investigation cursor (0x365E08): the step stick * delta is truncated to whole pixels every update, so at 120 a slow push
   would lose up to four times more. The cave truncates to quarters of a pixel: at a delta of 0.25 that is exactly the speed
   of the original at 1.
3. Screen shake (uQuakeEffect::move 0x21E67C): it moved the picture to a new random place every update. The cave gives a
   new one when its own clock (+0x48, in 1/30 s) reaches the next whole unit; in between the last one, kept with that
   number in the vector the object has at +0x58 and only ever sets to zero.
4. Noise filter (uTVNoiseFilter, 0x2952C8): new grain and one step of its moving band (+0x70 -= +0x74) every update. Now the
   band moves by step * delta and the grain changes 30 times a second (count of quarters in the unused byte +0x49).
5. List of revised insights (uSpiritAssertionChangeGUI, states 0x38EE08 and 0x38F19C): the rows slid 1/16 and the marker 1/7 of a
   place every update; now that times delta.
6. Evidence under the magnifier and fingerprints (uInvestigationEvidenceGUI): zoom (0x389370, called with +-1) and the place
   of the active area (0x2E5830, called with +-1) moved a fixed step every update that the button or the arrow is held.
7. Movies with a cursor on them (uMoviePointOut, uMovieSpiritualism): the movie engine makes the whole game wait for the next
   picture of the movie, 30 a second. Now it only asks if it is time: if not, the movie keeps its picture and the game goes on.
8. Fast forward and rewind of the point-out movies: as many jumps a second as before.
9. Script player: 2/30 s after each command that waits. 10. Bottom screen panel: the last 2/30 s of its opening and closing. See DONE and PANEL.
11. Examination cursor dragged with the pen: it went a quarter as far, see DRAG.
The caves of 9 and 10 are in the zeros after the end of the code; the others sit in three runs of no-ops (mov r0, r0), in the sMain constructor, at 0x4980EC and at 0x417B68; the code now jumps over them.
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
import asm

asm.BIN = os.environ.get("ARM_NONE_EABI", asm.BIN)
CODE_BASE = 0x100000
W = lambda *x: struct.pack("<%dI" % len(x), *x)


def code_at(addr, src):
    return b"".join(W(w) for _, w in asm.assemble(addr, ".fpu vfpv2\n" + src))


NOPS, NOPS_END = 0x2A1834, 0x2A190C  # 54 x mov r0, r0
CURSOR = 0x365E80  # s0, s1 = step x, y in pixels; s3 is free until 0x365EBC
CURSOR_ASM = f"""
vadd.f32 s0, s0, s0
vadd.f32 s1, s1, s1
vadd.f32 s0, s0, s0
vadd.f32 s1, s1, s1
vcvt.s32.f32 s0, s0
vcvt.s32.f32 s1, s1
vldr s3, quarter
vcvt.f32.s32 s0, s0
vcvt.f32.s32 s1, s1
vmul.f32 s0, s0, s3
vmul.f32 s1, s1, s3
b {CURSOR + 8:#x}
quarter:
.float 0.25
"""

QUAKE = 0x21E7B4  # bl 0x4A257C (random place in s0-s2); sAppGUI clears the shake every update, so it is given again
QUAKE_ASM = """
vldr s0, [r4, #0x48]
ldr r2, [r4, #0x64]
vcvt.s32.f32 s1, s0
vmov r3, s0
vmov r1, s1
cmp r3, #0
beq pick
cmp r1, r2
addeq r1, r4, #0x58
vldmiaeq r1, {s0, s1, s2}
bxeq lr
pick:
str r1, [r4, #0x64]
push {r4, lr}
bl 0x4a257c
add r1, r4, #0x58
vstmia r1, {s0, s1, s2}
pop {r4, pc}
"""
GRAIN = 0x2952D8  # r0 = filter on; 0x2952E0: new grain; 0x295328: the band
GRAIN_ASM = f"""
cmp r0, #0
beq 0x295328
vldr s0, [r4, #0x1c]
ldrb r0, [r4, #0x49]
vadd.f32 s0, s0, s0
vadd.f32 s0, s0, s0
vcvtr.s32.f32 s0, s0
vmov r1, s0
add r0, r0, r1
cmp r0, #4
movhs r0, #0
strb r0, [r4, #0x49]
blo 0x295328
b 0x2952e0
"""
BAND = 0x295330  # s0 = place, s1 = step
BAND_ASM = f"""
vldr s2, [r4, #0x1c]
vmls.f32 s0, s1, s2
b {BAND + 4:#x}
"""
ROWS, MARKER = 0x38EEDC, 0x38F1F8  # vldr s0 = the part of a place that is moved now; s7 is free
PART_ASM = """
vldr s0, part
vldr s7, [r4, #0x1c]
vmul.f32 s0, s0, s7
b {back:#x}
part:
.word {part:#x}
"""
NOPS2, NOPS2_END = 0x4980EC, 0x498134  # 18 x mov r0, r0
HELD_ASM = """
vldr s2, [r0, #0x1c]
vmul.f32 s0, s0, s2
vmul.f32 s1, s1, s2
b {to:#x}
"""
ZOOM, AREA = 0x389370, 0x2E5830
ZOOM_CALLS, AREA_CALLS = (0x38AC28, 0x38AC74, 0x3899C8, 0x389A10), (0x3896D0, 0x38970C, 0x389748)
AREA_JUMP = 0x389528
NOPS3, NOPS3_END = 0x417B68, 0x417BA4  # 15 words
# Movies with something to do on them: uMovie +0x1EB (r4 + 0x1BB) = 1, +0x1ED (r4 + 0x1BD) = timer of the next picture set
MOVIE, MOVIE_LATER = 0x47860C, 0x478830  # update of the movie: here it gets the next picture; the end of the function
MOVIE_A, MOVIE_B, MOVIE_C = 0x2A18F4, 0x49811C, 0x417B8C  # the six free words at the end of each run
MOVIE_ASM = (f"ldrb r0, [r4, #0x1bb]\nldrb r1, [r4, #0x1bd]\ntst r0, r1\nbeq {MOVIE_C + 4:#x}\nldr r0, [r4, #0x1c0]\nb {MOVIE_B:#x}",
             f"mov r2, #0\nmov r3, #0\nsvc #0x24\ncmp r0, #0\nbne {MOVIE_LATER:#x}\nb {MOVIE_C:#x}",
             f"strb r0, [r4, #0x1bd]\nldr r0, [r4, #0x1ac]\nb {MOVIE + 4:#x}")
MOVIE_WAIT = 0x47BC8C  # sMovie::move waits for that timer, and the whole game with it; svc stays at the same address
MOVIE_WAIT_OLD = W(0xE5D401BD, 0xE3500000, 0x0A000008, 0xE3E02000, 0xE59401C0, 0xE3A05000, 0xE1A03002, 0xEF000024, 0xE1B01FA0,
                   0xE320F000, 0x1BF23A8F, 0xE5C451BD)
MOVIE_WAIT_ASM = """
ldrb r0, [r4, #0x1bd]
ldrb r1, [r4, #0x1bb]
cmp r0, r1
bls 0x47bcbc
mvn r2, #0
ldr r0, [r4, #0x1c0]
mov r3, r2
svc #0x24
lsrs r1, r0, #31
blne 0x10a6f8
mov r5, #0
strb r5, [r4, #0x1bd]
"""
# Fast forward and rewind of those movies (uPointOutMovie, 0x2919A4 and 0x291AB4): a jump, and in the next update one picture. After
# the picture +0x3C, "updates before the next call", is now 4, so that there are as many jumps a second as before.
SEEK, SEEK_BACK, SEEK_CAVE = 0x291A08, 0x291AF4, 0x417B98
# Cursor of an examination dragged with the pen (0x363EB8): way of the pen * 1.5 goes to 0x2E49EC, which multiplies it by the delta. Right for
# the stick (a speed), wrong for the pen (a distance): a quarter as far. This literal has one reader.
DRAG = 0x364050
# The script player (uScriptPlayer, 0x26175C). A command that waits ends in 0x24949C, which raises a flag (0x100) for the reader of the
# script; the reader sees it in the next update and reads on in another one: 2/30 s after every such command. Now the end leaves
# "minus the time that is missing" in the command's timer (+0x2CC, zero by then), and the player raises the flag when it reaches zero,
# or at once while a button or the screen is held (what a press starts must show at once). Only if the player is running (+0x218 & 1) and
# its reader is in state 3, the one that comes to IDLE; in any other the flag goes up as before. +0x264 = 0: no command is waiting.
DONE_AT, IDLE_AT = 0x24949C, 0x261A88
DONE = 0x5DB0D0  # zeros after the end of the code, in its last page (free up to 0x5DC000)
PRESSED_ASM = """
ldr r2, pads
ldr r2, [r2]
ldr r1, [r2, #0x8c]
ldrb r2, [r2, #0x163]
orrs r1, r1, r2
"""
FLAG_ASM = """
mov r1, #0
str r1, [{r}, #0x2cc]
ldr r1, [{r}, #0x214]
ldr r2, [r1, #0x120]
orr r2, r2, #0x100
str r2, [r1, #0x120]
"""
DONE_ASM = """
mov r1, #0
str r1, [r0, #0x264]
str r1, [r0, #0x2c8]
ldr r1, [r0, #0x1c]
cmp r1, #0x3f400000
bhs now
ldr r1, [r0, #0x218]
tst r1, #1
beq now
ldr r1, [r0, #0x214]
ldr r1, [r1, #0x128]
cmp r1, #3
bne now
""" + PRESSED_ASM + """
bne now
vldr s0, [r0, #0x1c]
vldr s1, one
vsub.f32 s0, s0, s1
vadd.f32 s0, s0, s0
vstr s0, [r0, #0x2cc]
bx lr
now:
""" + FLAG_ASM.format(r="r0") + """
bx lr
one:
.float 1.0
pads:
.word 0x67a418
"""
IDLE_ASM = """
vldr s0, [r4, #0x2cc]
vldr s1, [r4, #0x1c]
vcmpe.f32 s0, #0
vmrs apsr_nzcv, fpscr
bge 0x261a9c
vadd.f32 s0, s0, s1
vldr s1, almost
vstr s0, [r4, #0x2cc]
vcmpe.f32 s0, s1
vmrs apsr_nzcv, fpscr
bge up
""" + PRESSED_ASM + """
beq 0x261a9c
up:
""" + FLAG_ASM.format(r="r4") + """
b 0x261a9c
almost:
.float -0.1
pads:
.word 0x67a418
"""
# Bottom screen panel (uSubPanelCtrlGUI): 0x2CA530 ends each phase (close, open) when its animations say they are over, and they say it
# some updates after their last picture: 3 to 7 VBlanks more in the original. PANEL holds that end 2/30 s, in the phase timer (+0x21C,
# that nobody else reads) as negative time, from -2.8 to -0.8 (one step must
# not jump over zero, or it would start again); not while a button or the screen is held.
PANEL_AT = 0x2CA530
PANEL_ASM = """
ldr r1, [r0, #0x1c]
cmp r1, #0x3f400000
bhs end
""" + PRESSED_ASM + """
bne end
vldr s0, [r0, #0x21c]
vcmpe.f32 s0, #0
vmrs apsr_nzcv, fpscr
bge first
vldr s1, almost
vcmpe.f32 s0, s1
vmrs apsr_nzcv, fpscr
bxlt lr
end:
push {r4, r5, r6, lr}
b 0x2ca534
first:
vldr s0, hold
vstr s0, [r0, #0x21c]
bx lr
almost:
.float -0.8
hold:
.float -2.8
pads:
.word 0x67a418
"""


def caves():
    """{name: address}, bytes"""
    at, c = {}, code_at(NOPS, f"b {NOPS_END:#x}")
    for name, src in (("cursor", CURSOR_ASM), ("quake", QUAKE_ASM), ("grain", GRAIN_ASM), ("band", BAND_ASM)):
        at[name] = NOPS + len(c)
        c += code_at(at[name], src)
    assert NOPS + len(c) <= MOVIE_A, len(c)
    return at, c


# (address, original bytes, new bytes)
def patches(maxfps):
    n = {120: 2, 60: 1, 30: 0}[int(maxfps)]
    double = ["vadd.f32 s0, s0, s0"] * n + ["nop"] * (2 - n)
    at, c = caves()
    marker = NOPS2 + 24
    zoom, area = NOPS3 + 4, NOPS3 + 20
    held = code_at(NOPS3, f"b {NOPS3_END:#x}") + code_at(zoom, HELD_ASM.format(to=ZOOM)) + code_at(area, HELD_ASM.format(to=AREA))
    slide = code_at(NOPS2, f"b {NOPS2_END:#x}") + code_at(NOPS2 + 4, PART_ASM.format(back=ROWS + 4, part=0x3D800000)) \
        + code_at(marker, PART_ASM.format(back=MARKER + 4, part=0x3E124925)) + W(0xE320F000)
    cursor = [(NOPS, W(0xE1A00000) * (len(c) // 4), c),
              (CURSOR, W(0xEEBD0AC0), code_at(CURSOR, f"b {at['cursor']:#x}")),
              (0x365E8C, W(0xEEBD0AE0), code_at(0x365E8C, "vmov.f32 s0, s1")),
              (0x365EA0, W(0xEEB80AC0), W(0xE1A00000)),
              (QUAKE, code_at(QUAKE, "bl 0x4a257c"), code_at(QUAKE, f"bl {at['quake']:#x}")),
              (GRAIN, W(0xE3500000, 0x0A000011), code_at(GRAIN, f"b {at['grain']:#x}\nnop")),
              (BAND, W(0xEE300A60), code_at(BAND, f"b {at['band']:#x}")),
              (NOPS2, W(0xE320F000, 0xE320F000, 0xE1A00000) * (len(slide) // 12), slide),
              (ROWS, W(0xED9F0A90), code_at(ROWS, f"b {NOPS2 + 4:#x}")),
              (MARKER, W(0xED9F0A4F), code_at(MARKER, f"b {marker:#x}")),
              (NOPS3, W(0xE320F000, 0xE320F000, 0xE1A00000) * 3, held),
              *[(p, W(*[0xE1A00000] * 6) if p == MOVIE_A else W(0xE320F000, 0xE320F000, 0xE1A00000) * (len(x.split("\n")) // 3), code_at(p, x))
                for p, x in zip((MOVIE_A, MOVIE_B, MOVIE_C), MOVIE_ASM)],
              (SEEK, W(0xE320F000, 0xE320F000), code_at(SEEK, "mov r0, #{n}\nstr r0, [r4, #0x3c]".format(n=2 ** n))),
              (DRAG, struct.pack("<f", 1.5), struct.pack("<f", 1.5 * 2 ** n)),
              (SEEK_BACK, code_at(SEEK_BACK, "b 0x291b64"), code_at(SEEK_BACK, f"b {SEEK_CAVE:#x}")),
              (SEEK_CAVE, W(0xE320F000, 0xE320F000, 0xE1A00000), code_at(SEEK_CAVE, f"mov r0, #{2 ** n}\nstr r0, [r4, #0x3c]\nb 0x291b64")),
              (MOVIE, W(0xE59401AC), code_at(MOVIE, f"b {MOVIE_A:#x}")),
              (MOVIE_WAIT, MOVIE_WAIT_OLD, code_at(MOVIE_WAIT, MOVIE_WAIT_ASM)),
              (AREA_JUMP, code_at(AREA_JUMP, f"b {AREA:#x}"), code_at(AREA_JUMP, f"b {area:#x}")),
              *[(c, code_at(c, f"bl {ZOOM:#x}"), code_at(c, f"bl {zoom:#x}")) for c in ZOOM_CALLS],
              *[(c, code_at(c, f"bl {AREA:#x}"), code_at(c, f"bl {area:#x}")) for c in AREA_CALLS]]
    done = code_at(DONE, DONE_ASM)
    idle_at = DONE + len(done)
    idle = code_at(idle_at, IDLE_ASM)
    panel_at = idle_at + len(idle)
    panel = code_at(panel_at, PANEL_ASM)
    cursor += [(DONE, bytes(len(done + idle + panel)), done + idle + panel),
               (PANEL_AT, W(0xE92D4070), code_at(PANEL_AT, f"b {panel_at:#x}")),
               (DONE_AT, W(0xE5901214), code_at(DONE_AT, f"b {DONE:#x}")),
               (IDLE_AT, W(0x0A000003), code_at(IDLE_AT, f"beq {idle_at:#x}"))]
    return cursor + [(0x2A1EA8, W(0xE28F1F89, 0xE1A00004, 0xE1A00000, 0xED9F0A89, 0xE3A01000, 0xED840A0B, 0xED840A0C),
             code_at(0x2A1EA8, "\n".join(["vldr s0, [pc, #0x230]", "vstr s0, [r4, #0x2c]", *double, "mov r1, #0", "nop", "vstr s0, [r4, #0x30]"])))]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--max", type=float, default=120.0)
    ap.add_argument("--code", help="decompressed code.bin: check the original bytes first")
    a = ap.parse_args()
    ps = patches(a.max)
    for ad, old, new in ps:
        assert len(old) == len(new), hex(ad)
    if a.code:
        code = open(a.code, "rb").read()
        for ad, old, _ in ps:
            assert code[ad - CODE_BASE:ad - CODE_BASE + len(old)] == old, f"unexpected bytes at {ad:#x}: {code[ad - CODE_BASE:ad - CODE_BASE + len(old)].hex()}"
        print("original bytes OK")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "wb") as f:
        f.write(b"PATCH" + b"".join((ad - CODE_BASE).to_bytes(3, "big") + struct.pack(">H", len(d)) + d for ad, _, d in ps) + b"EOF")
    print(a.out, [(hex(x), len(d)) for x, _, d in ps])
