"""Which VBlanks bring a new picture: hash of the triangles per VBlank.  frame.py <state> [n] [keys script]"""
from um import *
import hashlib
e = boot(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
e.triangles(); o = []
play(e, sys.argv[3] if len(sys.argv) > 3 else f"NONE*{n}", lambda e: o.append(e.triangles()))
prev = None; s = ""; held = 0
for t in o:
    h = hashlib.md5(t.tobytes()).hexdigest() if len(t) else ""
    s += "." if not h else ("=" if h == prev else "#")
    if h: prev = h
print(sys.argv[1], "tris", max(len(t) for t in o), s)
