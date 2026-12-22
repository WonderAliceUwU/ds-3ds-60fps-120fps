"""Change words of main RAM inside a melonDS state: poke.py in.mln out.mln ADDRESS=VALUE[:bytes] ... (hex)

The state holds the 4 MB of main RAM as they are; they are found by a piece of the game's code (0x020935A4,
the scheduler). Used to load any scene, fill the special-attack meter, etc.: see GAME.md.
"""
import struct
import sys

CODE = (0x020935A4, bytes.fromhex("f0472de9"))  # push {r4-r10,lr}


def poke(src, dst, words):
    d = bytearray(open(src, "rb").read())
    sig = b"SPIDERMANFOF"
    base = None
    i = d.find(CODE[1])
    while i >= 0:
        b = i - (CODE[0] - 0x02000000)
        # the ROM header copy the BIOS leaves at 0x027FFE00 (mirror of 0x023FFE00)
        if b >= 0 and d[b + 0x3FFE00:b + 0x3FFE00 + 12] == sig:
            base = b
            break
        i = d.find(CODE[1], i + 4)
    if base is None:
        sys.exit("main RAM not found in the state")
    for a, v, n in words:
        d[base + (a & 0x3FFFFF):base + (a & 0x3FFFFF) + n] = (v & (1 << 8 * n) - 1).to_bytes(n, "little")
    open(dst, "wb").write(d)


if __name__ == "__main__":
    w = []
    for x in sys.argv[3:]:
        a, v = x.split("=")
        v, _, n = v.partition(":")
        w.append((int(a, 16), int(v, 16), int(n or 4)))
    poke(sys.argv[1], sys.argv[2], w)
