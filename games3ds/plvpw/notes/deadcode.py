"""Runs of code that nothing reaches: from the entry and every word of the image that points into .text, follow branches, calls, ADR and literals."""
import re
import struct
import sys

sys.path.insert(0, "games3ds/plvpw/notes")
import disa as d

LO, HI = d.B, d.B + d.TEXT
seen, todo = set(), [LO]
# words of rodata/data that look like code addresses (thumb bit too)
for i in range(d.TEXT // 4, len(d.W)):
    x = d.W[i]
    if LO <= x < HI and (x & 3) in (0, 1):
        todo.append(x)
thumb = set()
while todo:
    a = todo.pop()
    if a & 1:
        thumb.add(a & ~1)
        continue
    while LO <= a < HI and a not in seen:
        x = d.word(a)
        seen.add(a)
        c = x >> 28
        k = x >> 25 & 7
        if k == 5:
            o = x & 0xFFFFFF
            o -= (o & 0x800000) << 1
            t = a + 8 + 4 * o
            if c == 15:
                thumb.add(t + (x >> 23 & 2))
            else:
                todo.append(t)
            if c == 14 and not x >> 24 & 1:
                break
        elif x & 0x0F7F0000 == 0x051F0000 or x & 0x0F7F0000 == 0x051F0000:  # ldr rX, [pc, #]
            p = a + 8 + (x & 0xFFF) * (1 if x >> 23 & 1 else -1)
            if LO <= p < HI:
                seen.add(p & ~3)
                if LO <= d.word(p & ~3) < HI and not d.word(p & ~3) & 2:
                    todo.append(d.word(p & ~3))
            if x >> 12 & 15 == 15 and c == 14:
                break
        elif x & 0x0FFF0000 == 0x028F0000 or x & 0x0FFF0000 == 0x024F0000:  # adr
            r = (x >> 8 & 15) * 2
            v = x & 0xFF
            v = (v >> r | v << (32 - r)) & 0xFFFFFFFF if r else v
            t = a + 8 + (v if x & 0x00800000 else -v)
            if LO <= t < HI:
                todo.append(t & ~3)
        elif x & 0x0F7FF000 == 0x079FF000 - 0x00800000 + 0x00800000 or (x & 0x0E10F000 == 0x0610F000 and x >> 16 & 15 == 15):  # ldrls pc, [pc, r, lsl #2]: a table
            t = a + 8
            while LO <= d.word(t) < HI and not d.word(t) & 3:
                seen.add(t)
                todo.append(d.word(t))
                t += 4
        elif x & 0x0FE0F000 == 0x0080F000 and x >> 16 & 15 == 15:  # add pc, pc, r, lsl #2: a table of branches
            t = a + 8
            while d.word(t) >> 24 == 0xEA:
                todo.append(t)
                t += 4
        if c == 14 and (x & 0x0FFFFFF0 == 0x012FFF10 or x & 0x0E508000 == 0x08108000 or (x & 0x0C10F000 == 0x0410F000)):
            break  # bx, pop {..pc}, ldr pc
        a += 4


def thumb_calls(lo, hi):
    """Thumb bl / blx anywhere in .text (read as Thumb code, whatever it is) that go into lo..hi: a caller that the ARM walk cannot see"""
    b, out = d.D, []
    h = struct.unpack("<%dH" % (d.TEXT // 2), b[:d.TEXT])
    for i in range(len(h) - 1):
        x, y = h[i], h[i + 1]
        if x >> 11 == 30 and y >> 11 in (31, 29):
            o = (x & 0x7FF) << 12 | (y & 0x7FF) << 1
            o -= (o & 0x400000) << 1
            t = LO + 2 * i + 4 + o
            if y >> 11 == 29:
                t &= ~3
            if lo <= t < hi:
                out.append((LO + 2 * i, t))
    return out


def dead():
    runs, a = [], LO
    while a < HI:
        if a in seen:
            a += 4
            continue
        b = a
        while b < HI and b not in seen:
            b += 4
        runs.append((b - a, a))
        a = b
    return sorted(runs, reverse=True)


if __name__ == "__main__":
    r = dead()
    print("reached", len(seen) * 4, "of", d.TEXT, "thumb entries", len(thumb))
    for n, a in r[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]:
        print(f"{a:x} {n:#x} pushes {sum(a <= p < a + n for p in d.PUSH)} thumb {sum(a <= t < a + n for t in thumb)}",
              "called from Thumb:", [(hex(x), hex(t)) for x, t in thumb_calls(a, a + n)][:6])
