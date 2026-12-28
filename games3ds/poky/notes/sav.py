"""Make a save file for the bench and boot it: python sav.py <name> <zone> [x y z] -> states/<name>.st
Base = out/poky/sav0.bin (a save made in the first room). Blocks and CRC16 as in the XY save layout known from PKHeX."""
import os, shutil, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import zones
TREE = "save/Azahar/sdmc/Nintendo 3DS/" + "0" * 32 + "/" + "0" * 32 + "/title/00040000/00055e00/data/00000001/main"
def crc(b):
    c = 0xFFFF
    for x in b:
        c ^= x << 8
        for _ in range(8): c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
    return c
class Sav:
    def __init__(s, path=OUT + "/sav0.bin"):
        s.d = bytearray(open(path, "rb").read()); s.t = 0x65410 + 4; o = 0; s.b = []
        for n in range(55):
            l, = struct.unpack_from("<I", s.d, s.t + 8 * n); s.b.append((o, l)); o += (l + 0x1FF) & ~0x1FF
    def place(s, zone, x, y, z):
        o = s.b[4][0]; struct.pack_into("<H", s.d, o + 2, zone); struct.pack_into("<3f", s.d, o + 0x10, x, y, z)
    def bytes(s):
        for n, (o, l) in enumerate(s.b): struct.pack_into("<H", s.d, s.t + 8 * n + 6, crc(s.d[o:o + l]))
        return bytes(s.d)
def tree(name, data):
    dst = f"{OUT}/{name}"; shutil.rmtree(dst, ignore_errors=True); shutil.copytree(f"{OUT}/save", dst)
    open(f"{dst}/{TREE}", "wb").write(data)
def boot(name, frames=1500, ev=150, keys="MASH:A/START"):
    emu = new(name); ims = []
    play(emu, f"NONE*200,{keys}*{frames - 200}", lambda n: n % ev == 0 and ims.append((n, img(emu))), lambda n: n % ev >= ev - 7 or n >= frames - 7)
    sheet(ims, f"{OUT}/sheet_{name}.png"); return emu
if __name__ == "__main__":
    name, zone = sys.argv[1], int(sys.argv[2]); s = Sav()
    if zone >= 0: s.place(zone, *(map(float, sys.argv[3:6])))
    tree(name, s.bytes()); boot(name).save_state(f"{ST}/{name}.st")
