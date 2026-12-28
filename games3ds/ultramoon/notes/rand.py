"""Random buttons with the patch.   rand.py <state> <seed> <VBlanks>   Fails if the game stops drawing or the patch stops working."""
from um import *
import random
e = bootp(sys.argv[1]); r = random.Random(int(sys.argv[2])); n = [0, 0, 0]; e.triangles(); left = int(sys.argv[3])
def each(e):
    p = len(e.triangles()) > 0; n[0] += p; n[1] = 0 if p else n[1] + 1; n[2] = max(n[1:])
while left > 0:
    k = r.choice(["A", "A", "A", "B", "B", "X", "Y", "UP", "DOWN", "LEFT", "RIGHT", "START", "L", "R", "stick", "stick", "stick", "touch"]); d = r.choice([2, 4, 4, 30, 60]) if k == "stick" else 4
    if k == "stick": k = "stick:%.1f:%.1f" % (r.uniform(-1, 1), r.uniform(-1, 1))
    if k == "touch": k = "touch:%d:%d" % (r.randrange(320), r.randrange(240))
    g = r.choice([2, 10, 20]); play(e, f"{k}*{d},NONE*{g}", each); left -= d + g
print(sys.argv[1:], "pictures per VBlank %.3f" % (n[0] / int(sys.argv[3])), "longest without a picture", n[2], stats(e))
shot(e, f"tmp/rand_{sys.argv[1]}_{sys.argv[2]}.png")
