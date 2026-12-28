"""List or extract RomFS files of the decrypted ROM.
    python games3ds/poky/notes/romfs.py list | extract [suffix]     (-> out/poky/cro/)"""
import os, struct, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "Pokemon Y.3ds")

def files(f):
    f.seek(0x120); ncch = struct.unpack("<I", f.read(4))[0] * 0x200
    f.seek(ncch + 0x1B0); off = ncch + struct.unpack("<I", f.read(4))[0] * 0x200
    f.seek(off); h = f.read(0x60); assert h[:4] == b"IVFC"
    bs = 1 << struct.unpack_from("<I", h, 0x4C)[0]
    l3 = off + ((0x60 + struct.unpack_from("<I", h, 8)[0] + bs - 1) // bs) * bs
    f.seek(l3); hh = struct.unpack("<10I", f.read(40))
    f.seek(l3 + hh[3]); dm = f.read(hh[4]); f.seek(l3 + hh[7]); fm = f.read(hh[8])
    def dname(o):
        p, *_ = struct.unpack_from("<6I", dm, o); n = struct.unpack_from("<I", dm, o + 20)[0]
        s = dm[o + 24:o + 24 + n].decode("utf-16le")
        return "" if o == 0 else dname(p) + "/" + s
    i = 0
    while i < len(fm):
        par, _, d, size, _, n = struct.unpack_from("<IIQQII", fm, i)
        yield dname(par) + "/" + fm[i + 32:i + 32 + n].decode("utf-16le"), l3 + hh[9] + d, size
        i += 32 + ((n + 3) & ~3)

if __name__ == "__main__":
    with open(ROM, "rb") as f:
        L = list(files(f))
        if sys.argv[1] == "list":
            for n, o, s in L: print(f"{s:10d} {n}")
        else:
            suf = sys.argv[2] if len(sys.argv) > 2 else ".cro"
            d = os.path.join(ROOT, "out", "poky", "cro"); os.makedirs(d, exist_ok=True)
            for n, o, s in L:
                if n.endswith(suf):
                    f.seek(o); open(os.path.join(d, os.path.basename(n)), "wb").write(f.read(s)); print(s, n)
