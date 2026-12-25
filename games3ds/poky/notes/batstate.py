"""python batstate.py <state> "<keys>" <out> : saves states/<out>.st on the first VBlank where DllBattle is loaded (before any
battle sequence is read), so a battle can be compared from its first picture with both builds patched right after load_state."""
import sys, os
from drive import *
import p60
emu = new("ab_bs"); emu.run(1); emu.load_state(f"{ST}/{sys.argv[1]}.st")
def each(n):
    if "DllBattle" in p60.cros(emu): emu.save_state(f"{ST}/{sys.argv[3]}.st"); print("saved at", n, flush=True); os._exit(0)
play(emu, sys.argv[2], each, lambda n: True)
