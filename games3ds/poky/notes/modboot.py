"""Cold boot with the release installed (out/poky/modtest: a copy of the bench save with the mod in load/mods), Continue, and a look at
what the game loaded: every hook must be in memory, put there by Azahar and not by the bench.   python modboot.py <out state> [frames]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60
out = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 2400
emu = new("modtest"); L = p60.layout()
def state():
    b = p60.cros(emu) if emu.host(p60.CRS_PTR) and emu.read(p60.CRS_PTR) else {}
    r = {m: sum(emu.read(a + (0 if m == "code" else b[m])) == w for a, w in L[m].items()) for m in L if m == "code" or m in b}
    return {m: f"{v}/{len(L[m])}" for m, v in r.items()}, "boost", emu.read(p60.BOOST, "u8")
def each(i):
    if i % 300 == 0: print(i, *state(), flush=True)
play(emu, f"NONE*600,MASH:A*{n - 600}", each, lambda i: i % 60 > 50 or i > n - 8)
img(emu).save(f"{OUT}/modboot.png"); emu.save_state(f"{ST}/{out}.st"); sys.stdout.flush(); os._exit(0)
