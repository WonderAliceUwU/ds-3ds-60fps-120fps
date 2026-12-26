"""Build the exefs/code.ips of the Dual Destinies (USA) 120 fps patch.

    ARM_NONE_EABI=/path/to/arm-none-eabi- python games3ds/aa5/notes/make_ips.py OUT.ips [--max 120] [--base 30]
           [--code out/aa5/code.bin]

1. Limiter. The game's sMain constructor (0x26C718) loads mFps (30.0, the unit of the delta time) from
   0x26CFA0 and mMaxFps (60.0, the limiter) from 0x26CFA4. Nothing else reads those two words. mMaxFps
   becomes 120. Movies keep the 24 the game sets for them (0x203A98).
2. Investigation cursor (0x2F4778): the step stick * delta is truncated to whole pixels every update, so a
   slow push would lose more at 120 than at 60. The cave truncates to half pixels: at a delta of 0.25 that is
   exactly the speed of the original at 0.5. The cave replaces a run of no-ops (mov r0, r0) in the constructor.
3. Screen shake (uQuakeEffect::move 0x20AE4C): it moved the picture to a new random place every update, 60 a second. The cave
   gives a new one when its own clock (+0x48, in 1/30 s) reaches the next half unit; in between the last one again (sAppGUI
   clears the shake every update), kept with that number in the vector at +0x58, which the object only ever sets to zero.
4. Zoom of the evidence (0x313FC0, called with +-1 every update that a button or a touch button is held): now 2 * delta. The
   other two callers give it the place of the finger on the slider and the end of the way: they stay.
5. Cursor and camera of an examination dragged with the pen (0x2F2FE8): the way the pen went, times 1.5, is given to the
   function that multiplies by the delta, so at 120 the cursor went half as far. The 1.5 (0x2F3170, read only there) is now 3.

--base is for the bench: --base 15 --max 60 gives the game the same delta per update (0.25) as 120 fps does on
an emulator that only has 60 VBlanks a second (everything then runs at half speed).
"""
import argparse
import os
import struct
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
import asm

asm.BIN = os.environ.get("ARM_NONE_EABI", asm.BIN)
CODE_BASE = 0x100000
FPS, MAXFPS = 0x26CFA0, 0x26CFA4
NOPS, NOPS_END = 0x26C730, 0x26C7CC  # 39 x mov r0, r0
CURSOR, CURSOR_BACK = 0x2F47E0, 0x2F47F0
CAVE = NOPS + 4

# in: s0, s1 = step x, y (pixels); out: s4 = x, s0 = y, as at CURSOR_BACK. s5 is not used by the function.
CAVE_ASM = f"""
vadd.f32 s0, s0, s0
vadd.f32 s1, s1, s1
vcvt.s32.f32 s0, s0
vcvt.s32.f32 s1, s1
vcvt.f32.s32 s4, s0
vcvt.f32.s32 s0, s1
vldr s5, half
vmul.f32 s4, s4, s5
vmul.f32 s0, s0, s5
b {CURSOR_BACK:#x}
half:
.float 0.5
"""

QUAKE = 0x20AEEC  # bl 0x41EB90: random place in s0-s2 for r0 = r4 + 0x34
QUAKE_ASM = """
vldr s0, [r4, #0x48]
ldr r2, [r4, #0x64]
vadd.f32 s0, s0, s0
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
bl 0x41eb90
add r1, r4, #0x58
vstmia r1, {s0, s1, s2}
pop {r4, pc}
"""
ZOOM, ZOOM_CALLS = 0x313FC0, (0x3141F8, 0x31422C, 0x314828, 0x31484C)  # r0 = uInvestigationEvidenceGUI, s0 = +-1
ZOOM_ASM = f"""
vldr s1, [r0, #0x1c]
vadd.f32 s1, s1, s1
vmul.f32 s0, s0, s1
b {ZOOM:#x}
"""
DRAG = 0x2F3170


def f32(v):
    return struct.pack("<f", v)


def code_at(addr, src):
    return b"".join(struct.pack("<I", w) for _, w in asm.assemble(addr, ".fpu vfpv2\n" + src))


def patches(maxfps, base):
    """(address, original bytes, new bytes)"""
    caves, at = code_at(NOPS, f"b {NOPS_END:#x}"), []
    for src in (CAVE_ASM, QUAKE_ASM, ZOOM_ASM):
        at.append(NOPS + len(caves))
        caves += code_at(at[-1], src)
    assert at[0] == CAVE and NOPS + len(caves) <= NOPS_END, len(caves)
    call = lambda a, t: code_at(a, f"bl {t:#x}")
    out = [(NOPS, bytes.fromhex("0000a0e1") * (len(caves) // 4), caves),
           (CURSOR, bytes.fromhex("c00abdee"), code_at(CURSOR, f"b {CAVE:#x}")),
           (QUAKE, call(QUAKE, 0x41EB90), call(QUAKE, at[1])),
           *[(c, call(c, ZOOM), call(c, at[2])) for c in ZOOM_CALLS],
           (DRAG, f32(1.5), f32(3.0)),
           (MAXFPS, f32(60.0), f32(maxfps))]
    return out + ([(FPS, f32(30.0), f32(base))] if base != 30.0 else [])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--max", type=float, default=120.0)
    ap.add_argument("--base", type=float, default=30.0)
    ap.add_argument("--code", help="decompressed code.bin: check the original bytes first")
    a = ap.parse_args()
    ps = patches(a.max, a.base)
    if a.code:
        code = open(a.code, "rb").read()
        for addr, old, _ in ps:
            o = addr - CODE_BASE
            assert code[o:o + len(old)] == old, f"unexpected bytes at {addr:#x}"
        print("original bytes OK")
    with open(a.out, "wb") as f:
        f.write(b"PATCH" + b"".join((ad - CODE_BASE).to_bytes(3, "big") + struct.pack(">H", len(d)) + d
                                    for ad, _, d in ps) + b"EOF")
    print(a.out, [(hex(x), len(d)) for x, _, d in ps])
