"""Do things from a state and look.   go.py STATE "A6 w40 p T280,20,6 w60 p ..."   (as dual.py; p = picture, =NAME saves a state out/aa4/NAME.st;
R5.1 writes the main routine, 5 sub 1)
AA4_PATCH=1: with the patch, display at 120 Hz."""
import os
import sys

sys.path.insert(0, "games3ds/aa4/notes")
from aa4 import AA4
from dual import parse

pa = bool(os.environ.get("AA4_PATCH"))
g = AA4("go_" + (sys.argv[3] if len(sys.argv) > 3 else sys.argv[1]), fps=120 if pa else 60)
g.load(f"out/aa4/{sys.argv[1]}.st", patch=pa)
n = 0
for w in sys.argv[2].split():
    if w == "p":
        g.shot(f"p{n:02d}", 2)
        n += 1
    elif w[0] == "=":
        g.save_state(f"out/aa4/{w[1:]}.st")
    elif w[0] == "R":
        v = [int(x) for x in w[1:].split(".")] + [0, 0]
        g.write(0x3DE8FC, v[0] | v[1] << 8 | v[2] << 16)
    else:
        for k, g.touch, g.stick in parse(w):
            g.step(k)
        g.touch = g.stick = None
print(sys.argv[1], g.read_bytes(0x3DE8FC, 4).hex(), "message", hex(g.read(0x3DF544 + 0x4A, "u16")), flush=True)
os._exit(0)
