"""Models of the next frame's list with no partner in the last one's (they stay at 30).   unmatched.py <state> "<keys>" """
import collections
from lists import *
def segs(b):
    w = struct.unpack(f"<{len(b)//4}I", b); i = 0; o = []; uni = 0
    while i + 1 < len(w):
        h = w[i + 1]; r = h & 0xFFFF; n = h >> 20 & 0x7FF
        if r == 0x2C1: uni += 1
        elif r == 0x238 or r in (0x22E, 0x22F):
            if uni: o.append(w[i + 3] if r == 0x238 else r)
            uni = 0
        i += 2 + n + (n & 1)
    return o
if __name__ == "__main__":
    e = boot(sys.argv[1]); tot = [0, 0, 0]; new = collections.Counter(); big = [0]
    def each(e):
        e0, L = snap(e); M, N = L[e0 ^ 1], L[e0]
        big[0] = max(big[0], L[0]["used"], L[1]["used"])
        if not (M["n"] and N["n"] and M["done"] == M["n"] and N["done"] == 0): return
        a, b = collections.Counter(segs(M["data"])), collections.Counter(segs(N["data"])); d = b - a
        tot[0] += 1; tot[1] += sum(b.values()); tot[2] += sum(d.values()); new.update(d)
    play(e, sys.argv[2], each)
    print(sys.argv[1], "frames", tot[0], "models", tot[1], "without partner", tot[2], "longest list %#x" % big[0], "same new model again", [(hex(k), n) for k, n in new.most_common(6)])
