"""Project Mirai DX bench run on the azahar-rf core.

usage: EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=<m> python games3ds/mirai/notes/bench.py <ips|none> <frames> "<script>"
       [--shots N] [--load ST] [--save ST] [--tag T]
Installs the IPS (or none) as load/mods/0004000000148C00/exefs/code.ips in the bench save dir
out/mirai/save_<tag>, cold boots (or loads ST), runs the drive-style script (KEY*n, mash:K:n, wait*n, touch:X:Y*n)
and writes a screenshot every N VBlanks to out/mirai/<tag>/. Prints per-60-VBlank new-image counts (top screen).
"""
import os, sys, shutil, zlib, argparse
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "games3ds/tools"))
from emu3ds import Emu3DS

ROM = os.path.join(ROOT, "roms/Hatsune Miku Project Mirai DX.3ds")
TID = "0004000000148C00"

def script(spec):
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if part.startswith("mash:"):
            _, k, n = part.split(":")
            for i in range(int(n)):
                yield [k] if i % 8 < 2 else []
        elif part.startswith("touch:"):
            xy, _, n = part[6:].partition("*")
            x, y = xy.split(":")
            for _ in range(int(n or 1)):
                yield ("touch", int(x), int(y))
        else:
            k, _, n = part.partition("*")
            for _ in range(int(n or 1)):
                yield [] if k == "wait" else k.split("+")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ips"); ap.add_argument("frames", type=int); ap.add_argument("script", nargs="?", default="")
    ap.add_argument("--shots", type=int, default=0); ap.add_argument("--load"); ap.add_argument("--save")
    ap.add_argument("--tag", default="run")
    a = ap.parse_args()
    out = os.path.join(ROOT, "out/mirai", a.tag); os.makedirs(out, exist_ok=True)
    save = os.path.join(ROOT, "out/mirai", "save_" + a.tag)
    mod = os.path.join(save, "Azahar/load/mods", TID, "exefs")
    os.makedirs(mod, exist_ok=True)
    tgt = os.path.join(mod, "code.ips")
    if a.ips == "none":
        if os.path.exists(tgt): os.remove(tgt)
    else:
        shutil.copy(a.ips, tgt)
    emu = Emu3DS(ROM, savedir=save)
    if a.load:
        emu.load_state(a.load)
    keys = list(script(a.script))
    last = None; new = 0; counts = []
    for f in range(a.frames):
        k = keys[f] if f < len(keys) else None
        emu.touch = k[1:] if isinstance(k, tuple) else None
        emu.step(None if isinstance(k, tuple) else k)
        if emu.fb:
            data, w, hh, pitch = emu.fb
            h = zlib.crc32(data[:pitch * hh // 2])
            new += h != last; last = h
        if (f + 1) % 60 == 0:
            counts.append(new); new = 0
        if a.shots and (f + 1) % a.shots == 0:
            emu.screenshot(os.path.join(out, "%06d.png" % (f + 1)))
    if counts:
        print("new top images per 60 VBlanks:", " ".join(map(str, counts)))
    if a.save:
        emu.save_state(a.save)
    emu.close()

if __name__ == "__main__":
    main()
