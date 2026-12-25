"""Which script commands each scene uses (from the .gmd script files): tells what kind of place it is.

    python games3ds/aa5/notes/kinds.py            command counts over all scenes
    python games3ds/aa5/notes/kinds.py E129       scenes that use a command
Prints command names and scene numbers only, never the text.
"""
import collections
import re
import struct
import sys

sys.path.insert(0, "games3ds/aa5/notes")
import romfs


K1, K2 = b"fjfajfahajra;tira9tgujagjjgajgoa", b"mva;eignhpe/dfkfjgp295jtugkpejfu"


def text(d):
    """The string block of a .gmd (at the end of the file) is XORed with two 32-byte keys."""
    n = struct.unpack_from("<I", d, 0x20)[0]
    return bytes(c ^ K1[i % 32] ^ K2[i % 32] for i, c in enumerate(d[-n:]))


def commands():
    f, o = romfs.files()
    out = {}
    for k, (a, s) in o.items():
        if k.startswith("script/_output/_sce"):
            f.seek(a)
            d = text(f.read(s))
            out[k.split("/")[-1][1:-8]] = collections.Counter(
                m.group(1).decode() for m in re.finditer(rb"<([A-Z_]+\d*)[ >]", d))
    return out


if __name__ == "__main__":
    c = commands()
    if len(sys.argv) > 1:
        print(*sorted(k for k, v in c.items() if sys.argv[1] in v))
    else:
        t = collections.Counter()
        for v in c.values():
            t.update({k: 1 for k in v})
        print(len(c), "scripts;", " ".join(f"{k}:{n}" for k, n in t.most_common()))
