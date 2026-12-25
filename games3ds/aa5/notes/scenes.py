"""The game's own scene table (table/APP_TABLE_ID_SCENARIO.prp): index scenario chapter scene script, one per line."""
import struct
import sys

sys.path.insert(0, "games3ds/aa5/notes")
import romfs


def table():
    f, o = romfs.files()
    a, s = o["table/APP_TABLE_ID_SCENARIO.prp"]
    f.seek(a)
    d = f.read(s)
    out, p = [], 0x1D8
    # list entry: u16 class, u16 index, then [u32 size] fields in order: count + value
    p = d.index(b"\x03\x00\x01\x00\x5f\x00\x00\x00")
    while p < len(d) and d[p:p + 2] == b"\x03\x00":
        q = p + 8
        v = []
        for k in range(3):
            v.append(struct.unpack_from("<i", d, q + 4)[0]); q += 8
        q += 4
        e = d.index(b"\0", q); name = d[q:e].decode(); q = e + 1
        st = struct.unpack_from("<ii", d, q)
        out.append((len(out), *v, name, st[1]))
        n = d.find(b"\x03\x00" + struct.pack("<H", len(out) + 1), q)
        if n < 0:
            break
        p = n
    return out


if __name__ == "__main__":
    for r in table():
        print(*r)
