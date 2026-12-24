"""Find the projection matrices the game sends to the GPU, with the tests azahar-rf uses for its 16:9 top screen.

    python games3ds/aa5/notes/projscan.py STATE [VBLANKS]

Reads the PICA command lists left in the linear heap (float uniform uploads, register 0x2C0) and reports the
uniform rows that WideScreenPolicy would take as a plain (P) or camera-combined (C) projection, with their ratio.
"""
import collections
import math
import struct
import sys

sys.path.insert(0, "games3ds/tools")
from emu3ds import Emu3DS

ROM = "roms/Phoenix Wright Ace Attorney Dual Destinies.3ds"


def rows(vals):
    """Uniform rows as x, y, z, w (uploads go w first)."""
    return [vals[i:i + 4][::-1] for i in range(0, len(vals) - 3, 4)]


def test(r):
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    a, b, c, d = r
    if d[0] == d[1] == d[3] == 0 and abs(abs(d[2]) - 1) < 1e-3:
        one, other = max(map(abs, a[:2])), max(map(abs, b[:2]))
        if one and other and (a[0] == 0) != (a[1] == 0) and (b[0] == 0) != (b[1] == 0):
            return "P", max(one, other) / min(one, other)
    for rev in (0, 1):
        A, B, C, D = (x[rev:rev + 3] for x in r)
        n = [dot(x, x) for x in (A, B, C, D)]
        if min(n) <= 0 or not all(map(math.isfinite, n)):
            continue
        if dot(C, D) ** 2 < (1 - 1e-4) * n[2] * n[3]:
            continue
        if all(dot(x, y) ** 2 <= 1e-5 * i * j for x, y, i, j in
               ((A, B, n[0], n[1]), (A, D, n[0], n[3]), (B, D, n[1], n[3]))):
            return "C" + "r" * rev, math.sqrt(max(n[0], n[1]) / min(n[0], n[1]))


e = Emu3DS(ROM, savedir="out/aa5/save_scan/save")
e.run(1)
e.load_state(sys.argv[1])
e.run(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
e.screenshot("out/aa5/projscan.png")
RAM = {}
for base in range(0x14000000, 0x1C000000, 0x1000):
    if e.host(base):
        RAM[base] = e.read_bytes(base, 0x1000)


def words(addr, n):
    out = b""
    while len(out) < 4 * n:
        page = RAM.get((addr + len(out)) & ~0xFFF)
        if page is None:
            return None
        out += page[(addr + len(out)) & 0xFFF:]
    return struct.unpack("<%dI" % n, out[:4 * n])


# matrices are uploaded as [0x80000000 | index][header 0x2C0] [v0][header 0x2C1, n extra words][v1..vn], as floats
found, sample, uploads = collections.Counter(), {}, 0
for base, page in RAM.items():
    for off in range(0, 0x1000, 8):
        cfg, h = struct.unpack_from("<II", page, off)
        if h & 0x7FFFFFFF != 0x000F02C0 or cfg & 0x7FFFFFA0 or not cfg >> 31:
            continue
        w = words(base + off + 8, 2)
        if not w or w[1] & 0x800FFFFF not in (0x000F02C1,) or (w[1] >> 20) & 0x7FF < 15:
            continue
        n = (w[1] >> 20) & 0x7FF
        raw = words(base + off + 8, n + 2)
        if not raw:
            continue
        uploads += 1
        r = rows([struct.unpack("<f", struct.pack("<I", x))[0] for x in (raw[0],) + raw[2:]])
        for i in range(len(r) - 3):
            t = test(r[i:i + 4])
            if t:
                k = (t[0], (cfg & 0xFF) + i, round(t[1], 4))
                found[k] += 1
                sample.setdefault(k, r[i:i + 4])
print("matrix uploads", uploads, "recognised", sum(found.values()))
for k, n in found.most_common(12):
    print(n, k, [[round(x, 4) for x in q] for q in sample[k]])
