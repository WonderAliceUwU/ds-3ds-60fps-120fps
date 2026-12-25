"""Bench helpers for Ultra Moon.
play(emu, "A*4,NONE*30,stick:0:1*60") runs a key script; every tool here uses that syntax."""
import os, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, ROOT + "/games3ds/tools")
from emu3ds import Emu3DS
OUT = ROOT + "/out/um/"
ROM = ROOT + "/roms/Pokemon Ultra Moon.3ds"

def boot(state=None, save="save", render=False, **k):
    e = Emu3DS(ROM, savedir=OUT + save, **k)
    e.run(1)
    if state:
        e.load_state(OUT + "st/" + state + ".st")
    e.render(render)
    return e

def parse(script):
    for part in script.split(","):
        if "*" in part:
            k, n = part.rsplit("*", 1)
        else:
            k, n = part, 1
        yield k, int(n)

def play(e, script, each=None):
    for k, n in parse(script):
        e.stick = e.touch = None
        keys = None
        if k.startswith("stick:"):
            e.stick = tuple(float(v) for v in k.split(":")[1:])
        elif k.startswith("touch:"):
            e.touch = tuple(int(v) for v in k.split(":")[1:])
        elif k != "NONE":
            keys = k
        for _ in range(n):
            e.step(keys)
            if each: each(e)
    e.stick = e.touch = None

def shot(e, name):
    e.render(True); e.run(4); e.screenshot(OUT + name); e.render(False)

def bootp(state, defs=(), patch=True, **k):
    """State with the patch written into the code before it is compiled (fresh process, right after the load)."""
    sys.path.insert(0, ROOT + "/games3ds/ultramoon/src")
    import build
    e = boot(state, **k)
    if patch:
        for a, d in build.build(defs): e.write_bytes(a, d)
        e.write_bytes(0x6D3F10, bytes(0x44))
    return e

def stats(e):
    import struct
    return dict(zip(("count", "skipped", "segs", "undo", "cuts"), struct.unpack("<5I", e.read_bytes(0x6D3F28, 20))))
