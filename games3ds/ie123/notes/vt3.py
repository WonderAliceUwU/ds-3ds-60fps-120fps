"""Screen classes of a game CRO: name -> the vtables whose GetName returns it.   vt3.py [1|2|3] [filter]
A GetName is `ldr/adr r0, name; bx lr`; every table word that points to it belongs to a vtable, whose start is the word
after the (0, typeinfo) pair before it."""
import re, sys
from port3 import BASE, words


def names(g):
    W, B = words(g), BASE[g]
    raw = b"".join(w.to_bytes(4, "little") for w in W)
    pre = {1: b"iz1_", 2: b"iz2_", 3: b"iz3ogre_"}[g]
    out = {}
    for m in re.finditer(pre + rb"C\w+\0", raw):
        out[B + m.start()] = m.group()[len(pre):-1].decode()
    fn = {}
    for i in range(len(W) - 1):
        x, a = W[i], B + 4 * i
        if W[i + 1] != 0xE12FFF1E:
            continue
        v = None
        if (x & 0x0F7FF000) == 0x051F0000:
            j = i + 2 + ((x & 0xFFF) if x & 0x800000 else -(x & 0xFFF)) // 4
            v = W[j] if 0 <= j < len(W) else None
        elif (x & 0x0FFFF000) in (0x028F0000, 0x024F0000):
            r = 2 * ((x >> 8) & 15)
            k = (((x & 0xFF) >> r) | ((x & 0xFF) << (32 - r))) & 0xFFFFFFFF if r else x & 0xFF
            v = a + 8 + (k if x & 0x800000 else -k)
        if v in out:
            fn[a] = out[v]
    res = {}
    for i, w in enumerate(W):
        if w in fn:
            j = i
            while j > i - 40 and not (W[j - 2] == 0 and W[j] != 0 and B <= W[j] < B + 4 * len(W) and W[j - 1] >= B or W[j - 1] == 0 and W[j - 2] == 0):
                j -= 1
            res.setdefault(fn[w], []).append((B + 4 * j, i - j))
    return res


if __name__ == "__main__":
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    f = sys.argv[2] if len(sys.argv) > 2 else ""
    for n, v in sorted(names(g).items()):
        if f in n:
            print(f"{n:36s}", " ".join(f"{a:X}(+{k})" for a, k in v))
