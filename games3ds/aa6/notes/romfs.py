"""List or read the RomFS of the .3ds (decrypted), without extracting it.

    python games3ds/aa6/notes/romfs.py ls [PATTERN]
    python games3ds/aa6/notes/romfs.py get PATH DEST      (DEST inside out/, never in git)
"""
import fnmatch
import struct
import sys

ROM = "roms/Phoenix Wright Ace Attorney Spirit of Justice.3ds"


def files():
    f = open(ROM, "rb")
    f.seek(0x4000)
    h = f.read(0x200)
    base = 0x4000 + struct.unpack_from("<I", h, 0x1B0)[0] * 0x200 + 0x1000  # level 3 after the IVFC header block
    f.seek(base)
    n = struct.unpack("<10I", f.read(40))
    f.seek(base + n[3]); dirs = f.read(n[4])
    f.seek(base + n[7]); fil = f.read(n[8])
    out = {}

    def walk(d, path):
        _, _, sub, first, _, ln = struct.unpack_from("<6I", dirs, d)
        while first != 0xFFFFFFFF:
            _, sib, off, size, _, l = struct.unpack_from("<IIQQII", fil, first)
            out[path + fil[first + 32:first + 32 + l].decode("utf-16le")] = (base + n[9] + off, size)
            first = sib
        while sub != 0xFFFFFFFF:
            _, sib, _, _, _, l = struct.unpack_from("<6I", dirs, sub)
            walk(sub, path + dirs[sub + 24:sub + 24 + l].decode("utf-16le") + "/")
            sub = sib
    walk(0, "")
    return f, out


if __name__ == "__main__":
    f, o = files()
    if sys.argv[1] == "ls":
        for k, (a, s) in sorted(o.items()):
            if fnmatch.fnmatch(k, sys.argv[2] if len(sys.argv) > 2 else "*"):
                print(s, k)
    else:
        a, s = o[sys.argv[2]]
        f.seek(a)
        open(sys.argv[3], "wb").write(f.read(s))
