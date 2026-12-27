"""Make a libretro core usable by Emu3DS.draw() on recent macOS, once per core file.

    python games3ds/tools/prepare_core.py out/azahar/azahar_rf_libretro.dylib

draw() changes one vtable slot of the software renderer. macOS seals the segment that holds it (__DATA_CONST), so the
segment gets another name and loses the read-only flag, and the file is signed again (ad hoc). For cores built here (with
symbols) it also writes CORE.draw.json: where that slot, AddTriangle and an empty method are.
"""
import json
import struct
import subprocess
import sys

NAME = b"__DATA_CONSW".ljust(16, b"\0")
p = sys.argv[1]
d = bytearray(open(p, "rb").read())
segs, o = [], 32
for _ in range(struct.unpack_from("<I", d, 16)[0]):
    cmd, size = struct.unpack_from("<II", d, o)
    if cmd == 0x19:
        va, _, off, n = struct.unpack_from("<4Q", d, o + 24)
        name = bytes(d[o + 8:o + 24])
        if name.rstrip(b"\0") in (b"__DATA_CONST", b"__DATA_CONSW"):
            segs.append((va, off, n))
            struct.pack_into("<I", d, o + 68, struct.unpack_from("<I", d, o + 68)[0] & ~0x10)
            d[o + 8:o + 24] = NAME
            for k in range(struct.unpack_from("<I", d, o + 64)[0]):
                d[o + 72 + 80 * k + 16:o + 72 + 80 * k + 32] = NAME
    o += size
sym = {}
for line in subprocess.run(["nm", p], capture_output=True, text=True).stdout.splitlines():
    f = line.split()
    if len(f) == 3 and f[2].startswith("__ZN10SwRenderer18RasterizerSoftware"):
        sym[f[2][36:]] = int(f[0], 16)
fn = next((a for s, a in sym.items() if s.startswith("11AddTriangle")), None)
empty = next((a for s, a in sym.items() if s.startswith("8FlushAllEv")), None)
if fn and empty:
    slots = [va + i for va, off, n in segs for i in range(0, n - 7, 8)
             if struct.unpack_from("<Q", d, off + i)[0] & 0xFFFFFFFFF == fn]
    assert len(slots) == 1, slots
    json.dump([slots[0], fn, empty], open(p + ".draw.json", "w"))
    print("AddTriangle slot, function, empty method:", *map(hex, (slots[0], fn, empty)))
open(p, "wb").write(d)
subprocess.run(["codesign", "-f", "-s", "-", p], check=True)
