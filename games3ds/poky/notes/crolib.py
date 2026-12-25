"""CRO links offline: thunks(cro) -> {file offset of a linked word: target address in code.bin (or 'Module:seg+off')}
    python crolib.py <Cro> [target hex]      callers of a code.bin function from the CRO"""
import struct, sys
from armdis import OUT, load, xref, find
u = lambda d, o, n=1: struct.unpack_from(f"<{n}I", d, o)
def segs(d):
    o, n = u(d, 0xC8, 2); return [u(d, o + 12 * i, 3) for i in range(n)]   # offset, size, id
def text_end(name):
    d = open(f"{OUT}/cro/{name}.cro", "rb").read(); s = segs(d); return s[0][0] + s[0][1], s[1][0]
def cstr(d, o): return d[o:d.index(b"\0", o)].decode("latin1")
def links(name):
    d = open(f"{OUT}/cro/{name}.cro", "rb").read(); S = segs(d)
    c = open(f"{OUT}/cro/static.crs", "rb").read(); CS = segs(c); out = {}
    ex = {}
    eo, en = u(c, 0xD0, 2)
    for i in range(en):
        nm, tag = u(c, eo + 8 * i, 2); ex[cstr(c, nm)] = CS[tag & 15][0] + (tag >> 4)
    def batch(o, tgt):
        while True:
            tag, w, add = u(d, o, 3); out[S[tag & 15][0] + (tag >> 4)] = (tgt + add if isinstance(tgt, int) else tgt, w & 255)
            if w >> 8 & 255: break
            o += 12
    o, n = u(d, 0x100, 2)
    for i in range(n):
        nm, r = u(d, o + 8 * i, 2); s = cstr(d, nm); batch(r, ex.get(s, s))
    mo, mn = u(d, 0xF0, 2)
    ixs = u(c, 0xD8, 2)
    for i in range(mn):
        nm, ih, inn, ah, an = u(d, mo + 20 * i, 5); m = cstr(d, nm)
        for k in range(inn):
            ix, r = u(d, ih + 8 * k, 2)
            t = f"{m}#{ix}"
            if m == "|static|": tag = u(c, ixs[0] + 4 * ix)[0]; t = CS[tag & 15][0] + (tag >> 4)
            batch(r, t)
        for k in range(an):
            tag, r = u(d, ah + 8 * k, 2)
            batch(r, CS[tag & 15][0] + (tag >> 4) if m == "|static|" else f"{m}:{tag & 15}+{tag >> 4:#x}")
    return out
def callers(name, target):
    r = []
    for w, (t, ty) in links(name).items():
        if t == target:
            r += [("thunk", w)] + [("bl", x) for x in xref(name, w - 4)]
    return r
if __name__ == "__main__":
    if len(sys.argv) > 2: print([(k, hex(a)) for k, a in callers(sys.argv[1], int(sys.argv[2], 16))])
    else:
        print([tuple(map(hex, s)) for s in segs(open(f"{OUT}/cro/{sys.argv[1]}.cro", "rb").read())])
        L = links(sys.argv[1]); print(len(L)); print([(hex(k), hex(v[0]) if isinstance(v[0], int) else v[0], v[1]) for k, v in sorted(L.items())[:12]])
