"""Continue the game anywhere: python cont.py <out> <zone> [w<warp> | n<npc> | x,y,z] [frames]
From states/cont.st (the title's Continue menu) the save image in RAM is edited (place, party, items), then A.
-> states/<out>.st, out/poky/sheet_<out>.png. Block addresses in RAM: situation, items, party below."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import zones
SITU, ITEM, PARTY, STATUS, PLAYER = 0x08C68168, 0x08C67554, 0x08C79DA8, 0x08C79C2C, 0x08D04E80
def lc(d, seed):
    o = bytearray()
    for i in range(0, len(d), 2):
        seed = (seed * 0x41C64E6D + 0x6073) & 0xFFFFFFFF; o += struct.pack("<H", struct.unpack_from("<H", d, i)[0] ^ seed >> 16)
    return bytes(o)
def pk6(species, level, moves, ball=4, hp=None):
    p = bytearray(260); ec = 1
    struct.pack_into("<I", p, 0, ec); struct.pack_into("<HHI", p, 8, species, 0, 0); struct.pack_into("<I", p, 0x10, level ** 3)
    p[0x14] = 65; p[0x15] = 1; struct.pack_into("<I", p, 0x18, 0x12345678); p[0x1C] = 0; p[0x1D] = 0
    p[0x40:0x40 + 8] = "PK1\0".encode("utf-16le")
    for i, m in enumerate(moves): struct.pack_into("<H", p, 0x5A + 2 * i, m); p[0x62 + i] = 20
    struct.pack_into("<I", p, 0x74, 0x3FFFFFFF); p[0xB0:0xB4] = "a\0".encode("utf-16le")
    p[0xCA] = 100; p[0xDC] = ball; p[0xDD] = level; p[0xDF] = 25; p[0xE3] = 2
    struct.pack_into("<H", p, 6, sum(struct.unpack_from("<112H", p, 8)) & 0xFFFF)
    st = 10 + level * 3; p[0xEC] = level; struct.pack_into("<7H", p, 0xF0, hp or st, st, st, st, st, st, st)
    return bytes(p[:8]) + lc(p[8:0xE8], ec) + lc(p[0xE8:260], ec)
def place(emu, zone, at):
    z = zones.zone(zone); e = z["parts"][1]
    if at[0] == "w": o = z["warps"][int(at[1:] or 0)][0]; x, y, zz = struct.unpack_from("<HhH", e, o + 8)
    elif at[0] == "n": o = 12 + z["n"][0] * 0x14 + int(at[1:]) * 0x30; print(e[o:o + 0x30].hex(" ", 4)); x = y = zz = 0
    else: x, y, zz = map(float, at.split(","))
    print("zone", zone, "at", x, y, zz); 
    for a in (0x08C6709C, 0x08C67180, SITU, 0x08C6825C):      # the four copies of the place
        h = 2 if a in (0x08C6709C, SITU) else 0; emu.write(a + h, zone, 2); emu.write_bytes(a + 0x10, struct.pack("<3f", x, y, zz))
    for a in (0x8D03928, 0x8D043D0): emu.write(a, 0, 4)       # the first room's two characters: not in use
    assert emu.read(PLAYER, "u16") == 0xFF; emu.write(PLAYER + 2, zone, 2)     # the player's field character, in tiles
    for o in (0x5C, 0x88, 0xB4): emu.write_bytes(PLAYER + o, struct.pack("<3f", int(x / 18), int(y / 18), int(zz / 18)))
def party(emu, mons):
    for i, m in enumerate(mons): emu.write_bytes(PARTY + 260 * i, pk6(*m))
    emu.write(PARTY + 0x618, len(mons), 1)
    live(emu, mons)
LIVE = 0x08CE1C5C             # the party in play: six pointers to Pokemon (+4 core data, +8 battle stats), then the count
def live(emu, mons):          # the title's Continue menu may already have copied the (empty) party of the save here
    for i, m in enumerate(mons):
        p = emu.read(LIVE + 4 * i); assert emu.read(p) == 0x598A50; b = pk6(*m)
        emu.write_bytes(emu.read(p + 4), b[:0xE8]); emu.write_bytes(emu.read(p + 8), b[0xE8:])
    emu.write(LIVE + 24, len(mons), 4)
def items(emu, bag):          # {pouch offset: [(id, count), ...]}: 0 items, 0x640 key, 0x7C0 TM, 0x968 medicine, 0xA68 berries
    for o, l in bag.items():
        for i, (a, c) in enumerate(l): emu.write_bytes(ITEM + o + 4 * i, struct.pack("<HH", a, c))
MONS = [(658, 50, (57, 58, 157, 98)), (6, 50, (53, 19, 337, 89)), (25, 50, (85, 98, 86, 87))]
BAG = {0: [(4, 50), (1, 50), (50, 10)], 0x968: [(17, 20), (23, 5)]}
def start(emu, zone, at, frames=700, full=True, ev=0, ims=None):
    emu.run(1); emu.load_state(f"{ST}/{os.environ.get('CONT', 'cont')}.st"); emu.run(1); emu._pt = None
    if zone >= 0: place(emu, zone, at)
    if full: party(emu, MONS); items(emu, BAG)
    play(emu, f"A*6,NONE*20,A*6,NONE*{frames - 32}", (lambda n: ev and n % ev == 0 and ims.append((n, img(emu)))), lambda n: n < 60 or n >= frames - 8 or (ev and n % ev >= ev - 7))
if __name__ == "__main__":
    out, zone, at = sys.argv[1], int(sys.argv[2]), sys.argv[3]; n = int(sys.argv[4]) if len(sys.argv) > 4 else 700
    emu = new("ab_" + out); ims = []; start(emu, zone, at, n, ev=100, ims=ims); sheet(ims, f"{OUT}/sheet_{out}.png"); emu.save_state(f"{ST}/{out}.st")
