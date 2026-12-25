"""Run a key script from a state, with a picture every N frames in one sheet.
   go.py <state|-> <newstate|-> <every> "<script>" [repeat]"""
import sys, subprocess, os
from um import *
st, new, every, scr = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
rep = int(sys.argv[5]) if len(sys.argv) > 5 else 1
e = boot(None if st == "-" else st)
pics, n = [], [0]
def each(e):
    n[0] += 1
    if n[0] % every == every - 4: e.render(True)
    if n[0] % every == 0:
        p = OUT + f"tmp/{os.getpid()}_{len(pics):03d}.png"; e.screenshot(p); pics.append(p); e.render(False)
for _ in range(rep): play(e, scr, each)
if new != "-": e.save_state(OUT + "st/" + new + ".st")
subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/sheet.py", OUT + (new if new != "-" else "go") + ".png"] + pics)
for p in pics: os.remove(p)
