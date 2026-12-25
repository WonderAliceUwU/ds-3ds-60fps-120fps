"""Compile mid.c and make the patch: [(address, bytes)].   build.py  -> prints sizes
Code goes in the zero padding after .text and .rodata (Azahar runs code from both)."""
import os, struct, subprocess, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
GCC = os.environ.get("ARM_NONE_EABI", "arm-none-eabi-")
SRC, OUT = os.path.dirname(os.path.abspath(__file__)), ROOT + "/out/um/build/"
ROOM = [(0x5B9A00, 0x5BA000), (0x666950, 0x667000)]
HOOKS = [(0x401860, 0xEBFD49F1, "swapStub"), (0x40199C, 0xEBFD46F9, "hookVSync")]
LD = """SECTIONS {
  .a 0x%X : { *(.text.stub) *(.text.hookSwap) *(.text.hookVSync) *(.text.dist) *(.text.run) }
  .b 0x%X : { *(.text*) *(.rodata*) }
  /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }""" % (ROOM[0][0], ROOM[1][0])

def build(defs=()):
    os.makedirs(OUT, exist_ok=True)
    open(OUT + "stub.s", "w").write('.arch armv6k\n.arm\n.section .text.stub,"ax"\n.global swapStub\nswapStub: mov r1, r4\n b hookSwap\n')
    open(OUT + "l.ld", "w").write(LD)
    cmd = [GCC + "gcc", "-mcpu=mpcore", "-mfpu=vfpv2", "-mfloat-abi=softfp", "-Os", "-marm", "-ffreestanding", "-nostdlib",
           "-ffunction-sections", "-fno-toplevel-reorder", "-ffast-math", "-fno-tree-loop-distribute-patterns", "-Wall",
           *["-D" + d for d in defs], "-T", OUT + "l.ld", SRC + "/mid.c", OUT + "stub.s", "-o", OUT + "mid.elf", "-lgcc"]
    subprocess.run(cmd, check=True)
    out = []
    for i, s in enumerate((".a", ".b")):
        f = OUT + s[1:] + ".bin"
        subprocess.run([GCC + "objcopy", "-O", "binary", "-j", s, OUT + "mid.elf", f], check=True)
        d = open(f, "rb").read()
        if ROOM[i][0] + len(d) > ROOM[i][1]: raise SystemExit(f"{s}: {len(d):#x} bytes do not fit in {ROOM[i][1]-ROOM[i][0]:#x}")
        out.append((ROOM[i][0], d))
    syms = {l.split()[2]: int(l.split()[0], 16) for l in subprocess.check_output([GCC + "nm", OUT + "mid.elf"], text=True).splitlines() if len(l.split()) == 3}
    code = open(ROOT + "/out/um/code.bin", "rb").read()
    for a, d in out: assert not any(code[a - 0x100000:a - 0x100000 + len(d)]), hex(a)
    for a, old, sym in HOOKS:
        assert struct.unpack_from("<I", code, a - 0x100000)[0] == old, hex(struct.unpack_from("<I", code, a - 0x100000)[0])
        out.append((a, struct.pack("<I", 0xEB000000 | (syms[sym] - a - 8 >> 2) & 0xFFFFFF)))
    return out

if __name__ == "__main__":
    for a, d in build(sys.argv[1:]): print(hex(a), hex(len(d)))
