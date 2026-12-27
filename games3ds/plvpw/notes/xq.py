"""Scripts of the game (XQ32): xq.py PATH [FUNCTION]    functions, or the code of one: calls with their arguments. PATH in vs1.fa, or a file"""
import os
import struct
import sys
import zlib

sys.path.insert(0, "games3ds/plvpw/notes")
import fa


def load(path):
    d = open(path, "rb").read() if os.path.exists(path) else fa.get(path)
    m, nf, of, oj, nj, oi, ni, oa, na, ng, ostr = struct.unpack("<4s10H", d[:24])
    sec = lambda o: fa.unpack(d[o * 4:])
    F, I, A, S = sec(of), sec(oi), sec(oa), sec(ostr)
    s = lambda o: S[o:S.index(b"\0", o)].decode("shift-jis", "replace")
    fs = []
    for i in range(nf):
        n, crc, a, b, js, je, loc, par = struct.unpack_from("<iIhhhhhh", F, 24 * i)[:8]
        fs.append((s(n), a, b, loc, par))
    ins = [struct.unpack_from("<Hhhh", I, 12 * i) for i in range(ni)]
    args = [struct.unpack_from("<iI", A, 8 * i) for i in range(na)]
    return fs, ins, args, s


def names():
    """crc32 of the names of functions seen in the program"""
    out, d = {}, open("out/pl/code.bin", "rb").read()
    import re
    for w in set(re.findall(rb"[A-Za-z_][A-Za-z0-9_.:]{2,40}(?=\0)", d)):
        out[zlib.crc32(w) & 0xFFFFFFFF] = w.decode()
    return out


def show(path, fn=None):
    fs, ins, args, s = load(path)
    N = names()
    for f in fs:
        N[zlib.crc32(f[0].encode("shift-jis", "replace")) & 0xFFFFFFFF] = f[0]
    for n, a, b, loc, par in fs:
        if fn and fn not in n:
            continue
        print(f"{n}({par}) {b - a} instructions")
        if not fn:
            continue
        for k in range(a, b):
            ao, ac, ret, op = ins[k]
            v = []
            for t, x in args[ao:ao + ac]:
                v.append({1: lambda: struct.unpack("<i", struct.pack("<I", x))[0], 2: lambda: "#" + N.get(x, hex(x)), 3: lambda: round(struct.unpack("<f", struct.pack("<I", x))[0], 3), 4: lambda: f"${x}", 24: lambda: repr(s(x))}.get(t, lambda: f"{t}:{x:#x}")())
            print(f"  {k - a:3} op{op:#x} ${ret} <- {v}")


if __name__ == "__main__":
    show(*sys.argv[1:])
