"""Open a match of IE3 from a field state without walking: what CSubPlayScreen "map" does when a random encounter fires (0xA29C2C):
its state byte [[0x87EB4CC]+0x2C]+0xC becomes 0xB, with a table of rivals in the map info (0x8800374 +0x5BB0: seven pairs of
match id and weight, a record of rpgencountf.dat) because a map without encounters has none.

    startmatch3.py <field state> <id> <out state> "<hz120 script>" [every]     sheet of pictures: <out state>.png
Ids of random encounters of The Ogre: 0x65, 0x66, 0x69, 0x6B..."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hz120 import steps  # noqa: E402
from ie import make_emu  # noqa: E402
from PIL import Image  # noqa: E402

MAP = 0x8800374

if __name__ == "__main__":
    st, mid, out, script = sys.argv[1:5]
    every = int(sys.argv[5]) if len(sys.argv) > 5 else 60
    e = make_emu(st)
    for _ in range(30):
        e.step(None)
    e.write(MAP + 0x5BB0, 5, 4)
    rows = [(0x65, 30), (0x66, 30), (0x69, 20), (0x6B, 20), (0, 0), (0, 0), (0, 0)]     # record 0 of rpgencountf.dat
    if int(mid, 0) not in [i for i, _ in rows]:                 # any other id of games.dat (3-0xD: teams of eleven)
        rows[0] = (int(mid, 0), 30)
    for q, (i, w) in enumerate(rows):
        e.write(MAP + 0x5BB4 + 4 * q, i | (100 if i == int(mid, 0) else 0) << 16, 4)
    e.write(e.read(e.read(0x87EB4CC) + 0x2C) + 0xC, 0xB, 1)
    im = []
    for n, (k, t) in enumerate(steps(script)):
        e.touch = t
        e.step(k)
        if n % every == every - 1:
            e.screenshot(out + "_t.png")
            im.append(Image.open(out + "_t.png").convert("RGB").resize((200, 240)))
    e.touch = None
    e.save_state(out)
    mgr = e.read(0x87EB0FC)
    print("match manager", hex(mgr), "delta", e.read(0x87EB378))
    w = Image.new("RGB", (1600, 240 * ((len(im) + 7) // 8)))
    for i, q in enumerate(im):
        w.paste(q, (200 * (i % 8), 240 * (i // 8)))
    w.save(out + ".png")
