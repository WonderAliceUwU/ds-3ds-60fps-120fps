"""Opens any of the game's 139 scenes (and its 39 maps) by program, without playing the story.

    .venv/bin/python games/edgeworth120/notes/scenes.py EPISODE SCENE...     saves out/edgeworth120/st/s<E>_<NN>.mln (2 s in) and t<E>_<NN>.mln (10 s in)

How: from the title with 0x0211F594 (progress) = 5 every episode can be chosen; `pre<E>` is a state just before its first
scene loads. The loader, 0x0202A754, asks the episode's overlay for a record of 60 bytes (map, size, files, characters,
scripts); three instructions at 0x0202A7E0 put the record that is wanted in its place. The scene then runs its own events.
Needs the episode overlays as out/edgeworth120/ov202.bin ... ov206.bin (tools/rom.py extract)."""
import os
import random
import struct
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
from wm import M, ROOT, events, exec_on, hooks_off, keys  # noqa: E402

OUT = os.path.join(ROOT, "out", "edgeworth120")
RIGHTS = {1: 0, 2: 2, 3: 3, 4: 4, 5: 5}       # presses of RIGHT in the list of episodes


def pre(ep):
    """A state shortly before the first scene of the episode loads."""
    f = os.path.join(OUT, "st", f"pre{ep}.mln")
    if os.path.exists(f):
        return
    m = M("edgeworth120", 1, 4)
    m.f(n=600)
    m.w(0x0211F594, 5)
    for k in ["A", "A"] + ["RIGHT"] * RIGHTS[ep] + ["A", "A", "A"]:
        m.f(k, n=5)
        m.f(n=65)
    exec_on(0x0202A7E0)
    events()
    names = [f"tmp{ep}_{j}" for j in (0, 1)]
    for i in range(900):
        if i % 4 == 0:
            m.save(names[i // 4 % 2])
        m.f("A", n=3)
        m.f(n=9)
        if len(events()):
            q = i // 4 % 2 if i % 4 > 1 else 1 - i // 4 % 2
            os.replace(os.path.join(OUT, "st", names[q] + ".mln"), f)
            break
    hooks_off()
    for x in names:
        if os.path.exists(os.path.join(OUT, "st", x + ".mln")):
            os.remove(os.path.join(OUT, "st", x + ".mln"))


def records(ep):
    b, r = open(os.path.join(OUT, f"ov{201 + ep}.bin"), "rb").read(), []
    for o in range(0, len(b) - 60, 4):
        n, w, h, f = struct.unpack_from("<IHHI", b, o)
        if 1 <= n <= 39 and 256 <= w <= 1536 and 192 <= h <= 1024 and w % 8 == h % 8 == 0 and 0x4FF <= f < 0x5B5:
            r.append((0x022AD800 + o, n, w, h))
    return r


def go(ep, i):
    pre(ep)
    m, at = M("edgeworth120", 1, 4, f"pre{ep}"), records(ep)[i][0]
    old = [(x, m.r(x)) for x in (0x0202A7E0, 0x0202A7E4, 0x0202A7E8, 0x0202A87C)]
    for (x, _), v in zip(old, (0xE59F7000, 0xEA00001B, at, 0xE3A01000)):    # ldr r7, =record; b 0x0202A858; entry 0
        m.w(x, v)
    exec_on(0x0202A87C)
    events()
    for k in range(560):
        m.f("A" if k % 14 < 3 else 0)
        if len(events()):
            break
    for x, v in old:
        m.w(x, v)
    hooks_off()
    return m


def drags(seed, n):
    """Strokes of the stylus: press, move at some speed, stay, lift; and now and then a button, to go on."""
    r, out = random.Random(seed), []
    while len(out) < n:
        if r.random() < .25:
            out += [(keys(r.choice(["A", "A", "B", "X", "Y", "R", "L"])), None)] * 4 + [(0, None)] * r.choice((4, 20))
            continue
        x, y = r.randrange(8, 248), r.randrange(8, 184)
        for _ in range(r.choice((1, 2, 3))):
            u, v, k = r.randrange(4, 252), r.randrange(4, 188), r.choice((6, 12, 24, 48))
            out += [(0, (x + (u - x) * i // k, y + (v - y) * i // k)) for i in range(k)] + [(0, (u, v))] * r.choice((0, 0, 10))
            x, y = u, v
        out += [(0, None)] * r.choice((2, 6, 20))
    return out[:n]


if __name__ == "__main__":
    ep = int(sys.argv[1])
    for i in map(int, sys.argv[2:] or range(len(records(ep)))):
        m = go(ep, i)
        for d in range(45):
            m.f("A" if d % 2 else 0, n=3)
            m.f(n=11)
            if d in (9, 44):
                m.save(f"{'s' if d == 9 else 't'}{ep}_{i:02d}")
        print(ep, i, "map", m.r(0x0212B4F4), flush=True)
