"""Mash a script for K rounds, one picture and state per round.  mash.py <state> <prefix> <rounds> "<script>" [repeats per round]"""
import subprocess
from um import *
st, pre, k, scr, rep = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5])
e = boot(st); ps = []
for i in range(k):
    for _ in range(rep): play(e, scr)
    p = OUT + f"tmp/{pre}_{i:02d}.png"; shot(e, f"tmp/{pre}_{i:02d}.png"); ps.append(p)
    e.save_state(OUT + f"st/{pre}{i}.st")
subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/sheet.py", OUT + pre + ".png"] + ps)
