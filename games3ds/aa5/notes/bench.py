"""Bench run of Dual Destinies with an optional mod; logs sMain and takes screenshots.

    python games3ds/aa5/notes/bench.py TAG VBLANKS [--ips F] [--load ST] [--save ST] [--keys "400:A,900:A"]
           [--every 60] [--shots 120] [--secs 55]

Each run has its own save dir out/aa5/save_TAG; log and screenshots go to out/aa5/TAG/. A key is held 6
VBlanks. Stops after --secs seconds of wall time (and still saves the state).
"""
import argparse
import os
import shutil
import sys
import time

sys.path.insert(0, "games3ds/tools")
from emu3ds import Emu3DS

ROM = "roms/Phoenix Wright Ace Attorney Dual Destinies.3ds"
TID = "00040000000F1400"
SMAIN = 0x57AE38  # pointer to sMain

ap = argparse.ArgumentParser()
ap.add_argument("tag")
ap.add_argument("vblanks", type=int)
ap.add_argument("--ips")
ap.add_argument("--load")
ap.add_argument("--save")
ap.add_argument("--keys", default="")
ap.add_argument("--every", type=int, default=60)
ap.add_argument("--shots", type=int, default=0)
ap.add_argument("--cheat", action="store_true", help="rewrite mMaxFps = 60 every VBlank, like the old cheat")
ap.add_argument("--max", type=float, help="write mMaxFps once at the start: branch an original state to 120")
ap.add_argument("--secs", type=float, default=55)
a = ap.parse_args()
save, out = f"out/aa5/save_{a.tag}/save", f"out/aa5/{a.tag}"
os.makedirs(out, exist_ok=True)
exefs = f"{save}/Azahar/load/mods/{TID}/exefs"
shutil.rmtree(f"{save}/Azahar/load/mods/{TID}", ignore_errors=True)
if a.ips:
    os.makedirs(exefs)
    shutil.copy(a.ips, exefs + "/code.ips")
e = Emu3DS(ROM, savedir=save)
if a.load:
    e.run(1)
    e.load_state(a.load)
keys = [(int(k.split(":")[0]), k.split(":")[1]) for k in a.keys.split(",") if k]
if a.max:
    e.write(e.read(SMAIN, "u32") + 0x30, a.max, "f32")
t0 = time.time()
for v in range(a.vblanks):
    if a.cheat and e.host(SMAIN) and e.read(SMAIN, "u32"):
        e.write(e.read(SMAIN, "u32") + 0x30, 60.0, "f32")
    e.step(next((k for s, k in keys if s <= v < s + 6), None))
    if v % a.every == a.every - 1:
        s = e.read(SMAIN, "u32") if e.host(SMAIN) else 0
        if s:
            print(v + 1, round(time.time() - t0, 1), *("%s=%.3f" % (n, e.read(s + o, "f32")) for n, o in
                  (("fps", 0x2C), ("max", 0x30), ("actual", 0x34), ("dt", 0x5C))), "t=%d" % e.read(s + 0x38, "u32"),
                  flush=True)
    if a.shots and v % a.shots == a.shots - 1:
        e.screenshot(f"{out}/{v + 1:05d}.png")
    if time.time() - t0 > a.secs:
        print("time limit at", v + 1, flush=True)
        break
if a.save:
    e.save_state(a.save)
