"""What reaches the screen: real pictures, change from one VBlank to the next.   lcd.py <state> "<keys before>" "<keys>" [name]
In a steady movement every VBlank must change, and the distance over two VBlanks must exceed the one over one."""
from um import *
import numpy as np
e = bootp(sys.argv[1]); play(e, sys.argv[2]); e.render(True); o = []
def each(e):
    d, w, h, p = e.fb; o.append(np.frombuffer(d, "u1").reshape(h, p)[:, :w * 4].astype("i2"))
play(e, sys.argv[3], each); o = o[4:]
for half, name in ((slice(0, 240), "top"), (slice(240, 480), "bottom")):
    f = lambda a, b: float(np.abs(a[half] - b[half]).mean())
    print(name, "step", " ".join("%.2f" % f(o[i], o[i + 1]) for i in range(len(o) - 1)))
    print(name, "two ", " ".join("%.2f" % f(o[i], o[i + 2]) for i in range(len(o) - 2)))
if len(sys.argv) > 4: e.screenshot(OUT + sys.argv[4])
