"""dual.py --draw, tiles.py and mids.py over many states, two pairs at a time.   tour.py SUFFIX "SCRIPT" STATE [STATE ...]"""
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

N = "games3ds/aat/notes/"


def one(st):
    t = st + sys.argv[1]
    a = subprocess.run([sys.executable, N + "dual.py", st, sys.argv[2], "--draw", "--tag", t, "--save", "out/aat/miss"], capture_output=True, text=True)
    b = subprocess.run([sys.executable, N + "tiles.py", t], capture_output=True, text=True).stdout
    c = subprocess.run([sys.executable, N + "mids.py", t], capture_output=True, text=True).stdout
    open(f"out/aat/tiles_{t}.txt", "w").write(b)
    for f in glob.glob(f"out/aat/dual_{t}_*.pkl"):
        os.remove(f)
    line = [x for x in a.stdout.split("\n") if "steps/s" in x] or ["failed " + a.stderr[-200:]]
    print(line[0].replace(" | pictures/s 60", ""), "|", b.split("\n")[0].split(": ")[-1], "|", c.strip().split(": ")[-1], flush=True)


with ThreadPoolExecutor(int(os.environ.get("PAIRS", 2))) as ex:
    list(ex.map(one, sys.argv[3:]))
