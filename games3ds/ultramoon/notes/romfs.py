"""List / extract RomFS files of the ROM.   romfs.py ls | romfs.py get <substring> <outdir>"""
import os, struct, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, ROOT + "/games3ds/tools")
import ctr
ROM = ROOT + "/roms/Pokemon Ultra Moon.3ds"

def files(f):
    off, hdr = ctr._ncch(f)
    ro = off + struct.unpack_from("<I", hdr, 0x1B0)[0] * 0x200
    f.seek(ro); h = f.read(0x60)
    assert h[:4] == b"IVFC"
    mh = struct.unpack_from("<I", h, 8)[0]
    bs = 1 << struct.unpack_from("<I", h, 0x4C)[0]
    l3 = ro + (0x60 + mh + bs - 1) // bs * bs
    f.seek(l3); lh = struct.unpack("<10I", f.read(40))
    f.seek(l3 + lh[3]); dm = f.read(lh[4])
    f.seek(l3 + lh[7]); fm = f.read(lh[8])
    data = l3 + lh[9]
    def name(m, o, n): return m[o:o + n].decode("utf-16le")
    def walk(d, path):
        par, sib, child, ff, _, nl = struct.unpack_from("<6I", dm, d)
        p = path + name(dm, d + 24, nl) + "/"
        while ff != 0xFFFFFFFF:
            _, s, do, sz, _, nl = struct.unpack_from("<IIQQII", fm, ff)
            yield p + name(fm, ff + 32, nl), data + do, sz
            ff = s
        while child != 0xFFFFFFFF:
            yield from walk(child, p)
            child = struct.unpack_from("<6I", dm, child)[1]
    yield from walk(0, "")

if __name__ == "__main__":
    with open(ROM, "rb") as f:
        for n, o, s in list(files(f)):
            if sys.argv[1] == "ls": print(f"{s:10d} {n}")
            elif sys.argv[2] in n:
                os.makedirs(sys.argv[3], exist_ok=True)
                f.seek(o); open(os.path.join(sys.argv[3], os.path.basename(n)), "wb").write(f.read(s))
