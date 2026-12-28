"""Walk until a wild battle starts: python enc.py <state> "<path keys>" "<loop keys>" <out>
Saves states/<out>_pre.st (90 VBlanks before DllBattle loads) and prints the keys that lead to the battle."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60
def frames(spec): return [p.split("*")[0] for p in spec.split(",") for _ in range(int((p.split("*") + [1])[1]))]
def pack(f):
    r = []
    for k in f:
        if r and r[-1][0] == k: r[-1][1] += 1
        else: r.append([k, 1])
    return ",".join(f"{k}*{n}" for k, n in r)
st, path, loop, out = sys.argv[1:5]; F = frames(path) + frames(loop) * 40
emu = new("ab_" + out); emu.run(1); emu.load_state(f"{ST}/{st}.st"); hit = None
for i in range(0, len(F), 20):
    play(emu, pack(F[i:i + 20]), None, lambda n: False)
    if "DllBattle" in p60.cros(emu): hit = i + 20; break
print("battle loaded by VBlank", hit)
if hit:
    print("state after", hit - 90, "then keys:", pack(F[hit - 90:hit]))
    del emu
    import subprocess
    subprocess.run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/drive.py", st, out + "_pre", pack(F[:hit - 90]), "2000"])
