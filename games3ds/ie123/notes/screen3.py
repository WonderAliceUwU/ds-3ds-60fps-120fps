"""Open a screen of IE3 by its id from a field state, on the bench: what script command 0xAA18D4 does (0x66 shop, 0x5D equipment;
ids and classes in the factory 0xA27530). A shop needs its number, a byte at 0x880A4B0: its goods are record n of 0x40 bytes.

    screen3.py <field state with a team> <id hex> <shop number or -1> <out state>       original code; picture: <out state>.png"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ie import make_emu  # noqa: E402

if __name__ == "__main__":
    st, sid, shop, out = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3]), sys.argv[4]
    e = make_emu(st)
    for _ in range(20):
        e.step(None)
    man = e.read(0x87EB4CC)
    if shop >= 0:
        e.write(0x880A4B0, shop, 1)
    for i in (0, 1):        # one request for each of the two screens
        depth = e.read(man + 0xC + 4 * i) + 1
        e.write(man + i + 6, 1, 1)
        e.write(man + i + 4, 1, 1)
        e.write(man + depth * 6 + i * 3 + 0x16, sid, 1)
    for _ in range(240):
        e.step(None)
    print("screen classes", [hex(e.read(e.read(man + 0x2C + 4 * i))) for i in (0, 1)])
    e.screenshot(out + ".png")
    e.save_state(out)
