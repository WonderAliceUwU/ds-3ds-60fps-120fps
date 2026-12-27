"""The game's archive (vs1.fa inside the RomFS, Level-5 XFSA) read without extracting it.

    python games3ds/plvpw/notes/fa.py ls [PATTERN]
    python games3ds/plvpw/notes/fa.py get PATH DEST      (DEST inside out/, never in git)
"""
import fnmatch
import struct
import sys
import zlib

sys.path.insert(0, "games3ds/plvpw/notes")
import romfs


def unpack(b):
    """Level-5 compression: first word = size << 3 | method (0 none, 1 LZ10, 2 Huffman 4, 3 Huffman 8, 4 RLE, 5 zlib)"""
    w = struct.unpack_from("<I", b)[0]
    n, m, out, i = w >> 3, w & 7, bytearray(), 4
    if m == 0:
        return bytes(b[4:4 + n])
    if m == 1:
        while len(out) < n:
            f = b[i]; i += 1
            for k in range(8):
                if len(out) >= n:
                    break
                if f & 0x80 >> k:
                    c, d = b[i], b[i + 1]; i += 2
                    p = len(out) - ((c & 15) << 8 | d) - 1
                    for _ in range((c >> 4) + 3):
                        out.append(out[p]); p += 1
                else:
                    out.append(b[i]); i += 1
        return bytes(out[:n])
    if m in (2, 3):
        tree, size = i + 1, b[i]
        i += (size + 1) * 2
        half, node, root = None, b[tree], tree
        pos = root
        while True:
            code = struct.unpack_from("<I", b, i)[0]; i += 4
            for k in range(31, -1, -1):
                bit = code >> k & 1
                nxt = (pos & ~1) + ((b[pos] & 0x3F) + 1) * 2 + bit if pos != root else (root & ~1) + ((b[root] & 0x3F) + 1) * 2 + bit
                leaf = b[pos] & (0x40 if bit else 0x80)
                pos = nxt
                if leaf:
                    v = b[pos]
                    pos = root
                    if m == 3:
                        out.append(v)
                    elif half is None:
                        half = v
                    else:
                        out.append(half | v << 4); half = None
                    if len(out) >= n:
                        return bytes(out)
    if m == 4:
        while len(out) < n:
            f = b[i]; i += 1
            if f & 0x80:
                out += bytes([b[i]]) * ((f & 0x7F) + 3); i += 1
            else:
                out += b[i:i + (f & 0x7F) + 1]; i += (f & 0x7F) + 1
        return bytes(out[:n])
    return zlib.decompress(b[4:])


def files():
    f, o = romfs.files()
    base = o["vs1.fa"][0]
    f.seek(base)
    h = struct.unpack("<6IHHII", f.read(36))
    f.seek(base)
    head = f.read(h[5])
    dirs, ents, names = unpack(head[h[1]:h[2]]), unpack(head[h[3]:h[4]]), unpack(head[h[4]:h[5]])
    return f, base, h, dirs, ents, names


def name(names, o):
    return names[o:names.index(b"\0", o)].decode("shift-jis", "replace")


def table():
    """{path: (offset, size)}; a folder = crc, name of its first file << 14 | files, first folder << 16 | first file, own name << 14 | folders"""
    f, base, h, dirs, ents, names = files()
    out = {}
    for i in range(len(dirs) // 16):
        _, a, b, c = struct.unpack_from("<4I", dirs, 16 * i)
        d = name(names, c >> 14)
        for k in range(b & 0xFFFF, (b & 0xFFFF) + (a & 0x3FFF)):
            _, x, y = struct.unpack_from("<3I", ents, 12 * k)
            out[d + name(names, (a >> 14) + ((x >> 26) << 9 | y >> 23))] = (base + h[5] + ((x & 0x3FFFFFF) << 4), y & 0x7FFFFF)
    return f, out


def get(path, t=[]):
    if not t:
        t += table()
    a, s = t[1][path]
    t[0].seek(a)
    return t[0].read(s)


if __name__ == "__main__":
    f, t = table()
    if sys.argv[1] == "ls":
        for k, (a, s) in sorted(t.items()):
            if fnmatch.fnmatch(k, sys.argv[2] if len(sys.argv) > 2 else "*"):
                print(s, k)
    else:
        open(sys.argv[3], "wb").write(get(sys.argv[2]))
