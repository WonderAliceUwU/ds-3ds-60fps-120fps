"""Drive the bench: python drive.py <state|boot> <out state|-> "<KEYS*frames,...>" [every]
KEYS: names joined with +, NONE, T<x>_<y> (touch), S<x>_<y> (stick, -100..100). every = one shot per N
frames into a contact sheet out/poky/sheet_<out>.png. Env SAVE = save dir name (default out/poky/save).
"MASH:<k>*n" = k held 4 of every 16 frames; k may be a list A/START (alternating)."""
import os, sys
ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, ROOT + "/games3ds/tools")
from emu3ds import Emu3DS
from PIL import Image, ImageDraw
OUT = ROOT + "/out/poky"; ST = ROOT + "/games3ds/poky/states"

def new(save=None, **k):
    return Emu3DS(ROOT + "/roms/Pokemon Y.3ds", savedir=f"{OUT}/{save or os.environ.get('SAVE', 'save')}/save", **k)

def img(emu):
    d, w, h, p = emu.fb
    if emu.pixfmt == 1: return Image.frombuffer("RGBX", (w, h), d, "raw", "BGRX", p, 1).convert("RGB")
    return Image.frombuffer("RGB", (w, h), d, "raw", "BGR;16", p, 1)

SKIP = 0x8C6705C + 0x1EE   # [[sys+0x1C]+0x1EE] = 1: the game skips its own drawing for this loop (500 fps on the bench)

def play(emu, spec, each=None, draw=None):
    """draw(n) -> False: this frame need not be drawn (None: draw all)."""
    n = 0
    for part in spec.split(","):
        k, _, c = part.partition("*"); c = int(c or 1)
        for i in range(c):
            emu.touch = emu.stick = None; keys = None
            if k.startswith("MASH:"):
                ks = k[5:].split("/"); keys = ks[(n // 16) % len(ks)] if n % 16 < 4 else None
            else: keys = k
            if keys and keys[0] == "T" and keys[1:2].isdigit():
                emu.touch = tuple(int(v) for v in keys[1:].split("_")); keys = None
            elif keys and keys[0] == "S" and keys[1:2] in "-0123456789" and len(keys) > 1:
                a = keys[1:].split("_"); emu.stick = tuple(int(v) / 100 for v in a[:2]); keys = "+".join(a[2:]) or None
            elif keys == "NONE": keys = None
            if draw and not draw(n) and emu.host(SKIP) and emu.read(0x8C61A78 + 0x1C) == SKIP - 0x1EE: emu.write(SKIP, 1, 1)
            emu.step(keys); n += 1
            if each: each(n)
    emu.touch = emu.stick = None

def sheet(ims, path, cols=8, sz=(200, 240)):
    if not ims: return
    r = (len(ims) + cols - 1) // cols; s = Image.new("RGB", (cols * sz[0], r * sz[1])); d = ImageDraw.Draw(s)
    for i, (t, im) in enumerate(ims):
        x, y = i % cols * sz[0], i // cols * sz[1]; s.paste(im.resize(sz), (x, y)); d.text((x + 2, y + 2), str(t), (255, 0, 0))
    s.save(path)

if __name__ == "__main__":
    st, out, spec = sys.argv[1:4]; ev = int(sys.argv[4]) if len(sys.argv) > 4 else 60
    emu = new()
    if st != "boot": emu.run(1); emu.load_state(f"{ST}/{st}.st")
    lo, hi = map(int, os.environ.get('DRAW', '0-0').split('-'))      # DRAW=a-b: draw all of these VBlanks
    ims = []
    def each(n):
        if n % ev == 0: ims.append((n, img(emu)))
    total = sum(int((p.split('*') + [1])[1]) for p in spec.split(','))
    try: play(emu, spec, each, lambda n: n % ev >= ev - 7 or n >= total - 7 or lo <= n < hi)
    finally: sheet(ims, f"{OUT}/sheet_{out}.png")
    if out != "-": emu.save_state(f"{ST}/{out}.st")
    print("ok", len(ims))
DR = (lambda n: n < 110 or n % 8 >= 6) if os.environ.get("BAT") else (lambda n: False)      # BAT=1: battles stall when nothing is drawn
