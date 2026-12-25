"""Build the exefs/code.ips of the Dual Destinies (USA) 120 fps patch.

    ARM_NONE_EABI=/path/to/arm-none-eabi- python games3ds/aa5/notes/make_ips.py OUT.ips [--max 120] [--base 30]
           [--code out/aa5/code.bin]

1. Limiter. The game's sMain constructor (0x26C718) loads mFps (30.0, the unit of the delta time) from
   0x26CFA0 and mMaxFps (60.0, the limiter) from 0x26CFA4. Nothing else reads those two words. mMaxFps
   becomes 120. Movies keep the 24 the game sets for them (0x203A98).
2. Investigation cursor (0x2F4778): the step stick * delta is truncated to whole pixels every update, so a
   slow push would lose more at 120 than at 60. The cave truncates to half pixels: at a delta of 0.25 that is
   exactly the speed of the original at 0.5. The cave replaces a run of no-ops (mov r0, r0) in the constructor.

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
.fpu vfpv2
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


def f32(v):
    return struct.pack("<f", v)


def patches(maxfps, base):
    cave = b"".join(struct.pack("<I", word) for _, word in asm.assemble(CAVE, CAVE_ASM))
    assert CAVE + len(cave) <= NOPS_END
    jump = lambda a, b: struct.pack("<I", 0xEA000000 | ((b - a - 8) >> 2) & 0xFFFFFF)
    out = [(NOPS, jump(NOPS, NOPS_END) + cave), (CURSOR, jump(CURSOR, CAVE)), (MAXFPS, f32(maxfps))]
    return out + ([(FPS, f32(base))] if base != 30.0 else [])


def expected(addr, n):
    """Original bytes at each patched place (checked with --code)."""
    if addr == NOPS:
        return bytes.fromhex("0000a0e1") * (n // 4)
    return {CURSOR: bytes.fromhex("c00abdee"), MAXFPS: f32(60.0), FPS: f32(30.0)}[addr]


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
        for addr, data in ps:
            o = addr - CODE_BASE
            assert code[o:o + len(data)] == expected(addr, len(data)), f"unexpected bytes at {addr:#x}"
        print("original bytes OK")
    with open(a.out, "wb") as f:
        f.write(b"PATCH" + b"".join((ad - CODE_BASE).to_bytes(3, "big") + struct.pack(">H", len(d)) + d
                                    for ad, d in ps) + b"EOF")
    print(a.out, [(hex(x), len(d)) for x, d in ps])
