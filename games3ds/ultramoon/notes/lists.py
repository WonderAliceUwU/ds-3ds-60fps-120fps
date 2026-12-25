"""Parse the two GPU command lists of a state (last frame M, next frame N) and say what differs.
   lists.py <state> [keys script to run first]"""
from um import *
import struct, collections
G = 0x6AF110
def snap(e):
    S = e.read(0x6A3958); out = []
    for s in (0, 1):
        o = S + 0x50 + 0x4C * s
        f = [e.read(o + 4 * k) for k in range(12)]
        out.append(dict(buf=f[1], used=f[3], ents=f[6], n=f[8], done=f[9],
                        data=e.read_bytes(f[1], f[3]) if f[3] else b"", ent=e.read_bytes(f[6], 28 * f[8]) if f[8] else b""))
    return e.read(S + 0xE0), out
def cmds(b):
    """-> [(reg, mask, value, byte offset)]"""
    w = struct.unpack(f"<{len(b)//4}I", b); i = 0; o = []
    while i + 1 < len(w):
        v, h = w[i], w[i + 1]; reg, mask, n, inc = h & 0xFFFF, h >> 16 & 15, h >> 20 & 0x7FF, h >> 31
        o.append((reg, mask, v, 4 * i))
        for k in range(n):
            if i + 2 + k < len(w): o.append((reg + (k + 1) * inc, mask, w[i + 2 + k], 4 * (i + 2 + k)))
        i += 2 + n + (n & 1)
    return o
if __name__ == "__main__":
    e = boot(sys.argv[1])
    if len(sys.argv) > 2: play(e, sys.argv[2])
    for _ in range(4):
        e0, L = snap(e)
        if L[0]["n"] and L[1]["n"]: break
        e.step()
    for s in (0, 1):
        l = L[s]; print("list", s, hex(l["buf"]), "used", hex(l["used"]), "n", l["n"], "done", l["done"])
        if s == 0:
            for k in range(l["n"]): print("  ", k, " ".join("%08x" % x for x in struct.unpack_from("<7I", l["ent"], 28 * k)))
    c = [cmds(l["data"]) for l in L]
    print("cmds", len(c[0]), len(c[1]), "draws", [sum(1 for x in y if x[0] in (0x22E, 0x22F)) for y in c],
          "jumps", [sum(1 for x in y if x[0] in (0x23C, 0x23D)) for y in c])
    h = collections.Counter(x[0] for x in c[0]); print("regs", [(hex(r), n) for r, n in h.most_common(30)])
    if [x[0] for x in c[0]] == [x[0] for x in c[1]]:
        d = collections.Counter(a[0] for a, b in zip(*c) if a[2] != b[2]); print("same shape; differing regs", {hex(k): v for k, v in d.items()})
    else: print("shape differs")
