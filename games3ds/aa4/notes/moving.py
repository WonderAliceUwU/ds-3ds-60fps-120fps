"""What the drawn nodes change in each game step.   moving.py STATE [STEPS] [KEYS "w60 A"]"""
import collections
import struct
import sys

sys.path.insert(0, "games3ds/aa4/notes")
from aa4 import AA4

SCENES = 0x4A9BE0
FIELDS = {"tex": (0x10, 0xA0), "world": (0xA0, 0xD0), "d0": (0xD0, 0xE4), "color": (0xE4, 0xE8), "alpha": (0xE8, 0xEC)}


def lists(g):
    a, b = g.read(SCENES + 4), g.read(SCENES + 8)
    for i, s in enumerate(struct.unpack(f"<{(b - a) // 4}I", g.read_bytes(a, b - a))):
        if g.read(s + 4, "u8") & 1:
            for lst in (0xA6C4, 0x66A4):
                x, y = g.read(s + lst), g.read(s + lst + 4)
                if y > x:
                    d = struct.unpack(f"<{(y - x) // 4}I", g.read_bytes(x, y - x))
                    yield i, lst, d[::4]


def snap(g):
    return {n: (i, g.read_bytes(n, 0xF0)) for i, l, ns in lists(g) for n in ns if g.host(n)}


if __name__ == "__main__":
    st, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60
    g = AA4("mov_" + st)
    g.load(f"out/aa4/{st}.st")
    g.go(5)
    p, c, new, cnt = snap(g), collections.Counter(), 0, []
    for _ in range(n):
        g.go(1)
        q = snap(g)
        cnt.append(len(q))
        for a, (i, b) in q.items():
            if a not in p or p[a][1][:4] != b[:4]:
                new += 1
                continue
            for f, (x, y) in FIELDS.items():
                if p[a][1][x:y] != b[x:y]:
                    c[(i, f)] += 1
        p = q
    def ll(h, nx=0):
        q, k = g.read(h), 0
        while q and q != h:
            q, k = g.read(q), k + 1
        return k
    print(st, "nodes", min(cnt), max(cnt), "new", new, "changes(scene,field)", dict(c), "lists: 1130f8", ll(0x450DC8), "112320", ll(0x4A4004), "clocks", ll(0x52B40C), "vt", ll(0x452B3C))
