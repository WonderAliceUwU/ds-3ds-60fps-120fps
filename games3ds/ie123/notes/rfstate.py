"""Copy a state of the stock core or of the Retroid (.st, .st.xz, .cst) with the rf core's revision in its header, so the rf
core accepts it:  rfstate.py <in> <out>"""
import lzma
import os
import sys

REVISION = bytes.fromhex("9fa3232b1418edb486df56f03bafdebbffccad81")


def convert(src, dst):
    if not os.path.exists(src):
        src += ".xz"
    b = bytearray((lzma.open if src.endswith(".xz") else open)(src, "rb").read())
    i = b.find(b"CST\x1b")
    assert i >= 0, "no state header"
    b[i + 12:i + 32] = REVISION
    with open(dst, "wb") as fh:
        fh.write(b)


if __name__ == "__main__":
    convert(*sys.argv[1:3])
