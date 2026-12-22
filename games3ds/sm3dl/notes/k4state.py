"""120 fps (K=4) bench state: rf core at 120 emulated VBlanks/s, real-60 hooks built with K=4.
Loads w1map_rf (cold boot with the K=2 IPS on the rf core), writes the K=4 words, enters 1-1
with the route's key script at doubled VBlank counts (the game runs at its normal speed at 120)
and saves states/w11_k4.st. Usage: k4state.py   (needs out/sm3dl/rfmod4 with the K=4 code.ips)"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import sm, build_real
from emu3ds import Emu3DS, OPTIONS


def make(state, save="rfmod4", mult=2, K=4, debug=False):
    opts = dict(OPTIONS); opts["citra_is_new_3ds"] = "New 3DS"
    e = Emu3DS(sm.ROM, options=opts, savedir=os.path.join(sm.OUT, save), core="rf",
               vblank_mult=mult, debug=debug)
    e.run(1)
    e.load_state(state)
    if K:
        sm.apply(e, build_real.words(K))
    return e


if __name__ == "__main__":
    e = make(os.path.join(sm.STATES, "w1map_rf.st"))
    for step in "w:400 RIGHT:80 w:120 A:20 w:400 w:400 w:600".split():
        k, f = step.rsplit(":", 1)
        e.run(int(f), keys=None if k == "w" else k)
    e.screenshot(f"{sm.OUT}/shots/w11_k4.png")
    e.save_state(os.path.join(sm.STATES, "w11_k4.st"))
    print("saved; Mario X table walk", e.read(0x3EFB18, "f32"))
