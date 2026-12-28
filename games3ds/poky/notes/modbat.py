"""The installed mod (modboot.py) in a wild battle: python modbat.py <field state in tall grass, made with SAVE=modtest>
Walks until DllBattle is loaded, plays 300 VBlanks more and counts the hooks that Azahar put in it from the BPS."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drive import *
import p60
emu = new("modtest"); emu.run(1); emu.load_state(f"{ST}/{sys.argv[1]}.st"); L = p60.layout(); at = None; prev = [None, 0]
for i in range(120):
    play(emu, "LEFT*10" if i // 6 % 2 else "RIGHT*10", None, (lambda n: False))
    if "DllBattle" in p60.cros(emu): at = (i + 1) * 10; break
print("battle after", at, flush=True)
if at:
    def each(n):
        h = hash(emu.fb[0]); prev[1] += h != prev[0]; prev[0] = h
        if n % 100 == 0:
            b = p60.cros(emu); print(n, {m: f"{sum(emu.read(a + (b[m] if m != 'code' else 0)) == w for a, w in L[m].items())}/{len(L[m])}" for m in L if m == "code" or m in b}, "boost", emu.read(p60.BOOST, "u8"), "new pictures", prev[1], flush=True); prev[1] = 0
    play(emu, "NONE*300", each); img(emu).save(f"{OUT}/modbat.png")
sys.stdout.flush(); os._exit(0)
