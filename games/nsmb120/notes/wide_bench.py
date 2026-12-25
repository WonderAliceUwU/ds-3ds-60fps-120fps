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


play = b.chance
b.M = M
b.chance = lambda seed, n: [(k, None) for k, _ in play(seed, n)]
sys.argv[1:1] = ["nsmb120"]
sys.argv += ["--codes", both]
b.main()
