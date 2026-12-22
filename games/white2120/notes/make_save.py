"""Test saves for scenes the test games do not reach: takes a save, moves the player to another place and, in White 2
(whose test game is at the start of the story), adds a team, the bicycle and badges. For measuring only.

    python make_save.py <in.sav> <out.sav> <zone> <x> <y> <z> [Black save to take the team from | keep]
    keep = change only the position (for a save that is already advanced)
    x, z in tiles (whole matrix), y in tiles of height; zone = index in the zone table (narc a/0/1/2, 0x30 bytes
    per zone, last 12 bytes = x, y, z of a good place to appear)

Save layout (Black, White, Black 2, White 2): blocks at multiples of 0x100, each followed by u16 counter and u16
CRC-16 (init FFFF, poly 1021); the CRCs are repeated in the table at the end, which has its own. Two copies.
"""
import struct
import sys

BAG, PARTY, POS = 0x18400, 0x18E00, 0x19500
KEY_ITEMS = 0x4D8
# table of CRCs, its length and the offset of its own CRC, badges block, blocks: (number in the table, length)
WHITE2 = dict(table=0x25F00, size=0x94, own=0xA2, misc=0x21100,
              blocks={BAG: (25, 0x9EC), PARTY: (26, 0x534), POS: (28, 0xA8), 0x21100: (52, 0xF0)})
BLACK = dict(table=0x23F00, size=0x8C, own=0x9A, misc=0x21200,
             blocks={BAG: (25, 0x9C0), PARTY: (26, 0x534), POS: (28, 0x9C), 0x21200: (52, 0xEC)})


def crc(data):
    c = 0xFFFF
    for x in data:
        c ^= x << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
    return c


def place(b, zone, x, y, z):
    struct.pack_into("<HHIIIII", b, POS + 4, zone, 0xFFFF, 1, 0, x << 16, y << 16, z << 16)      # last entrance
    struct.pack_into("<IIII", b, POS + 0x80, zone, (x << 16) + 0x8000, y << 16, (z << 16) + 0x8000)     # player


def main(src, dst, zone, x, y, z, team=None):
    b = bytearray(open(src, "rb").read())
    g = next(g for g in (WHITE2, BLACK) if struct.unpack_from("<H", b, g["table"] + g["own"])[0]
             == crc(b[g["table"]:g["table"] + g["size"]]))
    TABLE, COPY = g["table"], g["table"] + 0x100
    keep = team == "keep"
    if team and not keep:
        t = open(team, "rb").read()
        b[PARTY:PARTY + 0x534] = t[PARTY:PARTY + 0x534]
    if g is WHITE2 and not keep:
        struct.pack_into("<HH", b, BAG + KEY_ITEMS, 450, 1)        # Bicycle
        struct.pack_into("<HH", b, BAG, 77, 99)                    # Max Repel
        b[g["misc"] + 4] = 0xFF                                    # badges
    place(b, zone, x, y, z)
    for o, (n, size) in g["blocks"].items():
        v = crc(b[o:o + size])
        struct.pack_into("<H", b, o + size + 2, v)
        struct.pack_into("<H", b, TABLE + 2 * n, v)
    struct.pack_into("<H", b, TABLE + g["own"], crc(b[TABLE:TABLE + g["size"]]))
    b[COPY:2 * COPY] = b[:COPY]
    open(dst, "wb").write(b)


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 7:
        raise SystemExit(__doc__)
    main(a[1], a[2], *(int(v, 0) for v in a[3:7]), *a[7:8])
