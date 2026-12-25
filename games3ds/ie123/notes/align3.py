"""Address map ina_main2 (IE2) -> ina_main3ogre (IE3), from an alignment of the whole code.

    .venv/bin/python games3ds/ie123/notes/align3.py [0xIE2ADDR ...]      # map addresses (code or data)

Code: words are masked (branch offsets, pc-relative offsets; nops dropped); runs of K words that occur once in each CRO
are anchors, grown in both directions, also through words that differ only in an immediate (struct offsets that moved).
Data: every pair of aligned pc-relative loads votes `IE2 literal -> IE3 literal`; so does every aligned bl/b for functions.
Cached in out/ie123/align3.pkl.
"""
import collections, os, pickle, sys
from port3 import BASE, NOP, OUT, mask, words

K = 7
CACHE = os.path.join(OUT, "align3.pkl")


def lit(W, i):
    x = W[i]
    if (x & 0x0F7F0000) == 0x051F0000:
        j = i + 2 + ((x & 0xFFF) if x & 0x800000 else -(x & 0xFFF)) // 4
        return W[j] if 0 <= j < len(W) else None


def bt(W, B, i):
    x = W[i]
    if (x >> 25) & 7 == 5 and x >> 28 != 15:
        return B + 4 * (i + 2 + (x & 0xFFFFFF) - ((x & 0x800000) << 1))


def build():
    W2, W3 = words(2), words(3)
    n2, n3 = (0xBFD618 - BASE[2]) // 4, 0x2CF000 // 4
    W2, W3f = W2, W3
    I2 = [i for i in range(0x60, min(n2, len(W2))) if W2[i] != NOP]
    I3 = [i for i in range(0x60, n3) if W3[i] != NOP]
    code = {}
    for f in (0, 1):
        S2, S3 = [mask(W2[i], f) for i in I2], [mask(W3[i], f) for i in I3]
        k = K if f == 0 else 2 * K
        c2, c3 = collections.Counter(), collections.Counter()
        g2 = [hash(tuple(S2[j:j + k])) for j in range(len(S2) - k)]
        g3 = [hash(tuple(S3[j:j + k])) for j in range(len(S3) - k)]
        c2.update(g2)
        c3.update(g3)
        p3 = {h: j for j, h in enumerate(g3) if c3[h] == 1}
        F2, F3 = [mask(W2[i], 1) for i in I2], [mask(W3[i], 1) for i in I3]
        done = set()
        for j, h in enumerate(g2):
            if c2[h] != 1 or h not in p3 or (j - p3[h], j // 1) in done:
                continue
            q = p3[h]
            a, b = j, q
            while a >= 0 and b >= 0 and F2[a] == F3[b]:
                code.setdefault(I2[a], collections.Counter())[I3[b]] += 1
                a, b = a - 1, b - 1
                if (j - q, a) in done:
                    break
            a, b = j + 1, q + 1
            while a < len(F2) and b < len(F3) and F2[a] == F3[b]:
                if (j - q, a) in done:
                    break
                code.setdefault(I2[a], collections.Counter())[I3[b]] += 1
                done.add((j - q, a))
                a, b = a + 1, b + 1
    data = {}
    for i, c in code.items():
        j, n = c.most_common(1)[0]
        for f in (lit, None):
            x, y = (lit(W2, i), lit(W3, j)) if f else (bt(W2, BASE[2], i), bt(W3, BASE[3], j))
            if x and y:
                data.setdefault(x, collections.Counter())[y] += 1
    code = {BASE[2] + 4 * i: BASE[3] + 4 * c.most_common(1)[0][0] for i, c in code.items()}
    data = {k: v.most_common(3) for k, v in data.items()}
    return code, data


def load():
    if os.path.exists(CACHE):
        return pickle.load(open(CACHE, "rb"))
    r = build()
    pickle.dump(r, open(CACHE, "wb"))
    return r


if __name__ == "__main__":
    code, data = load()
    print(len(code), "code words aligned,", len(data), "literals / branch targets")
    for a in sys.argv[1:]:
        a = int(a, 16)
        print(f"{a:08X}", "code", f"{code.get(a, 0):08X}", "votes", [(f"{y:X}", n) for y, n in data.get(a, [])])
