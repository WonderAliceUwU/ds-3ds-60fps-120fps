"""Try several scripts from one state, one picture after each.   walk.py <state> <prefix> "<s1>" "<s2>" ...   (saves <prefix>0.. too)"""
from um import *
import subprocess
st, pre = sys.argv[1:3]; e = boot(st); ps = []
for i, s in enumerate(sys.argv[3:]):
    if s.startswith("@"): e.load_state(OUT + "st/" + s[1:].split(",", 1)[0] + ".st"); s = s.split(",", 1)[1]
    play(e, s); shot(e, f"tmp/{pre}{i}.png"); e.save_state(OUT + f"st/{pre}{i}.st"); ps.append(OUT + f"tmp/{pre}{i}.png")
subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/sheet.py", OUT + pre + ".png"] + ps)
