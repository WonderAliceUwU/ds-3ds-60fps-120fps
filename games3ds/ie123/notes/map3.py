"""Take the player of IE3 to any map from a field state, on the bench: the check of the exits (0xA68F78) answers "inside" for half a
second while the first exit of the map leads to the map asked for.

    map3.py <field state> <map> <out state> [x,y,z]        picture: <out state>.png ; map "-": where that exit leads by itself
Exits: map info 0x8800374 + 0x4494, stride 0x78: centre +0xC, half size +0x14, name of the map +0x2E, arrival +0x50 (1/4096).
Names of the maps of IE3: `strings archive.fa | grep ie03o_minimap_` (mrNNbNN outdoors, mrNNiNN indoors)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ie import make_emu, put_words  # noqa: E402

INFO, EXIT, CHECK, NAME = 0x8800374, 0x8800374 + 0x4494, 0xA68F78, 0x880089C


def go(e, name, at=(0, 0, 0), wait=240):
    """name: map or None (the exit's own). Leaves e on the new map; returns its name (a map can send the player on)."""
    if name:
        for i, b in enumerate(name.encode().ljust(12, b"\0")):
            e.write(EXIT + 0x2E + i, b, 1)
        for i, v in enumerate(at):
            e.write(EXIT + 0x50 + 4 * i, int(v * 4096) & 0xFFFFFFFF, 4)
    old = {CHECK: e.read(CHECK), CHECK + 4: e.read(CHECK + 4)}
    put_words(e, {CHECK: 0xE3A0000A, CHECK + 4: 0xE12FFF1E})        # mov r0, #10; bx lr
    for i in range(wait):
        e.step(["UP"] if i < 60 else None)
        if i == 59:
            put_words(e, old)
    return e.read_bytes(NAME, 8).split(b"\0")[0].decode()


if __name__ == "__main__":
    st, name, out = sys.argv[1:4]
    at = tuple(float(v) for v in sys.argv[4].split(",")) if len(sys.argv) > 4 else (0, 0, 0)
    e = make_emu(st)
    for _ in range(30):
        e.step(None)
    print("map now", go(e, None if name == "-" else name, at))
    e.screenshot(out + ".png")
    e.save_state(out)
