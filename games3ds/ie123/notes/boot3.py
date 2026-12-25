"""Cold boot of the built mod (IE_MOD_OUT) into one version of IE3, and a new game up to the name entry.

    IE_MOD_OUT=chk120 EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=2 boot3.py ogre|spark|bomb [--field] [--save out.st]
Own save folder modtest/b3_<version> (copy of save_ie2_1212). Checks that every word of ie3.patches() is in RAM, prints
the engine's delta and the pictures' swaps, and leaves a contact sheet modtest/b3_<version>.png (one per 2 s).
--boot: only up to the selector (then --save it); --from <state>: go on from there (the CRO is still loaded from the mod).
--orig: the game without the mod (translation only), own folder b3_<version>_orig: base states for the bench (EMU3DS_VBLANK_MULT=1).
--field: a new game, A pressed until the first walkable field."""
import collections
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_mod as B  # noqa: E402
import ie3  # noqa: E402
from emu3ds import Emu3DS, OPTIONS  # noqa: E402
from hz120 import steps  # noqa: E402
from PIL import Image  # noqa: E402

V = sys.argv[1]
M = int(os.environ.get("EMU3DS_VBLANK_MULT", "1"))
XY = {"ogre": (270, 180), "spark": (53, 180), "bomb": (165, 188)}[V]
T = os.path.join(B.ROOT, "out", "ie123", "modtest")
ORIG = "--orig" in sys.argv
SAVE = os.path.join(T, "b3_" + V + ("_orig" if ORIG else ""))
if not os.path.exists(SAVE):
    shutil.copytree(os.path.join(B.ROOT, "out", "ie123", "save_ie2_1212"), SAVE, symlinks=True)
if ORIG:
    B.OUT = os.path.join(T, "nomod")      # an empty mod: install() adds only the translation layer
    os.makedirs(os.path.join(B.OUT, B.TID), exist_ok=True)
B.install(os.path.join(SAVE, "Azahar"))
emu = Emu3DS(B.ROM, options=dict(OPTIONS, citra_is_new_3ds="New 3DS"), savedir=SAVE)
if "--from" in sys.argv:
    emu.run(1)
    emu.load_state(sys.argv[sys.argv.index("--from") + 1])
t = "touch:%d:%d*8" % XY
BOOT = "mash:A:1800,-*600"      # up to the selector; A pressed later starts the last game played
if ORIG:
    BOOT = "mash:A:1800,-*2900"     # without the mod the opening film can play whole: the selector came at 4300
ENTER = f"{t},-*60,{t},-*500,A*4,-*200,A*4,-*400,A*4,-*200"
script = BOOT if "--boot" in sys.argv else ENTER if "--from" in sys.argv else BOOT + "," + ENTER
if "--field" in sys.argv:
    script += ",START*4,-*200,START*4,-*200" + ",A*4,-*200" * 5 + ",A*4,-*180,touch:99:217*8,-*150,mash:A:4000"
pics, n, d, sw = [], 0, collections.Counter(), set()
tmp = os.path.join(T, f"b3_{V}_t.png")
seq = list(steps(script))
for k, touch in seq:
    for _ in range(M):
        emu.touch = touch
        emu.step(k)
    n += 1
    if n % 120 == 0:
        emu.screenshot(tmp)
        pics.append(Image.open(tmp).convert("RGB").resize((200, 240)))
    if n > len(seq) - 120 and emu.host(ie3.DELTA3):
        d[emu.read(ie3.DELTA3)] += 1
if "--save" in sys.argv:
    emu.save_state(sys.argv[sys.argv.index("--save") + 1])
c = collections.Counter()
for a, (o, w) in ie3.patches().items():
    v = emu.read(a) if emu.host(a) else None
    c["unmapped" if v is None else "mod" if v == w else "original" if v == o else "other"] += 1
print(V, n, "frames; words", dict(c), "delta", dict(d))
w = Image.new("RGB", (1600, 240 * ((len(pics) + 7) // 8)))
for i, q in enumerate(pics):
    w.paste(q, (200 * (i % 8), 240 * (i // 8)))
w.save(os.path.join(T, f"b3_{V}.png"))
