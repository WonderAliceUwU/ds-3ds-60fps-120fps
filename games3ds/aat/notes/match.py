"""Find functions of Apollo Justice (out/aat/code_aa4.bin) in the Trilogy: same instructions, without addresses.   match.py ADDR...   | match.py all"""
import collections
import re
import struct
import sys

import capstone

MD = capstone.Cs(capstone.CS_ARCH_ARM, capstone.CS_MODE_ARM)


def load(path, text):
    d = open(path, "rb").read()
    w = struct.unpack("<%dI" % (len(d) // 4), d)
    n = text // 4
    starts = set()
    for i, x in enumerate(w[:n]):
        if x & 0xFFFF4000 == 0xE92D4000:
            starts.add(i)
        if x >> 28 != 15 and x >> 24 & 15 == 11:
            o = x & 0xFFFFFF
            o -= (o & 0x800000) << 1
            if 0 <= i + 2 + o < n:
                starts.add(i + 2 + o)
    s = sorted(starts)
    return w, n, s


def norm(x):
    """an instruction without what changes from one build to another: branches, literals, big immediates"""
    if x >> 25 & 7 == 5:
        return x & 0xFF000000
    if x & 0x0F7F0000 == 0x051F0000:
        return x & 0xFFFFF000
    if x & 0x0F3F0E00 == 0x0D1F0A00:
        return x & 0xFFFFFF00
    return x


A = load("out/aat/code_aa4.bin", 0x158D68)
T = load("out/aat/code.bin", 0x153594)


def body(M, i):
    import bisect
    w, n, s = M
    k = bisect.bisect_right(s, i)
    e = s[k] if k < len(s) else n
    return [norm(x) for x in w[i:min(e, i + 400)]]


def grams(b, n=4):
    return {tuple(b[i:i + n]) for i in range(max(1, len(b) - n + 1))}


IDX = collections.defaultdict(set)
BT = {}
for i in T[2]:
    BT[i] = grams(body(T, i))
    for g in BT[i]:
        IDX[g].add(i)


def find(addr, k=3):
    g = grams(body(A, (addr - 0x100000) // 4))
    c = collections.Counter()
    for x in g:
        if len(IDX[x]) < 200:
            for i in IDX[x]:
                c[i] += 1
    r = sorted(((2 * n / (len(g) + len(BT[i])), i) for i, n in c.items()), reverse=True)[:k]
    return [(round(s, 2), hex(0x100000 + 4 * i)) for s, i in r]


if __name__ == "__main__":
    for a in sys.argv[1:]:
        print(a, find(int(a, 16)))
