"""tools/bench120.py for the widescreen codes: python games/nsmb120/notes/wide_bench.py <logic|random|same|shake|rate> <state> ... [--at60]

The 120 codes and then the widescreen ones, with room for a wide upper screen; with --at60 only the widescreen ones, at 60.
Buttons only, no touches (see logic_keys.py). `same` compares the middle 256 pixels with the original's picture."""
import os
import sys

sys.path.insert(0, os.path.abspath(__file__ + "/../../../../tools"))
import bench120 as b  # noqa: E402

at60 = "--at60" in sys.argv
sys.argv = [x for x in sys.argv if x != "--at60"]
os.makedirs(os.path.join(b.wm.ROOT, "out/nsmb120"), exist_ok=True)
both = os.path.join(b.wm.ROOT, "out/nsmb120/wide60.txt" if at60 else "out/nsmb120/wide120.txt")
text = "" if at60 else open(os.path.join(b.wm.ROOT, "games/nsmb120/codes.txt")).read()
text += open(os.path.join(b.wm.ROOT, "games/nsmb120wide/codes.txt")).read()
if not os.path.exists(both) or open(both).read() != text:
    open(both + f".{os.getpid()}", "w").write(text)
    os.replace(both + f".{os.getpid()}", both)


class M(b.M):
    def __init__(self, game, refresh=1, arm9=1, state=None, codes=None, sav=None):
        super().__init__(game, 1 if at60 else refresh, arm9, state, codes, sav)
        if codes:
            self.wide()


# what is drawn, and where from: the wide picture has its own camera (W_LAYERS in caves/wide.s)
b.wm.Game.__init__ = (lambda f: lambda g, *a: (f(g, *a), g.bench["skip"].extend(DRAWN))[0])(b.wm.Game.__init__)
DRAWN = ["02085AB4-02085AB8", "02085B40-02085C04", "021B6954-021B6978",   # the last: the 3D camera, in 1-1
         "0217225C-021725E0",    # heights of the surface of water, lava and poison, from where it begins to be drawn
         "0237A000-02388000"]    # the tables of lines of the layers behind (heap; see 0x020CAC94 in GAME.md)
play = b.chance
b.M = M
b.chance = lambda seed, n: [(k, None) for k, _ in play(seed, n)]
sys.argv[1:1] = ["nsmb120"]
sys.argv += ["--codes", both]
b.main()
