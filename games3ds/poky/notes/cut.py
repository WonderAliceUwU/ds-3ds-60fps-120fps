"""python cut.py <state> "<keys>" <orig|patch> <n:out,n:out,...> : run from a state drawing everything and save states on the way,
so that one phase of a battle can be studied from its start instead of from the encounter. Patch states already hold the patch."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60
st, keys, m, cuts = sys.argv[1:5]; C = {int(c.split(":")[0]): c.split(":")[1] for c in cuts.split(",")}
emu = new("ab_" + m); emu.run(1); emu.load_state(f"{ST}/{st}.st")
if m == "patch": p60.apply(emu)
seen = set(p60.cros(emu)); L = p60.layout()
def each(n):
    if m == "patch":
        b = p60.cros(emu)
        for k in set(b) - seen:
            seen.add(k)
            for x, w in L.get(k, {}).items(): emu.write(b[k] + x, w, 4)
    if n in C: emu.save_state(f"{ST}/{C[n]}.st"); print("saved", n, C[n], flush=True)
    if n >= max(C): os._exit(0)
play(emu, keys, each)
