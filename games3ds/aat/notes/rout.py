"""Open the game's main routines directly: write the number at 0x3B1A30 in a running scenario and look.

    rout.py STATE ROUTINE[.SUB[.SUB2]],... [STEPS,STEPS...]      sheet out/aat/rout_TAG.png (TAG from the environment)
"""
import os
import sys

sys.path.insert(0, "games3ds/aat/notes")
from PIL import Image
import survey
from aat import AAT

st, jobs = sys.argv[1], sys.argv[2].split(",")
at = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [40, 160]
g, ims = AAT(os.environ.get("TAG", "rout")), []
for k in jobs:
    g.load(f"out/aat/{st}.st")
    v = [int(x) for x in k.split(".")] + [0, 0, 0]
    g.write(0x3B1A30, v[0] | v[1] << 8 | v[2] << 16)
    seen, n = [], 0
    for t in at:
        while n < t and survey.alive(g):
            n += 1
            r = g.read(0x3B1A30)
            if not seen or seen[-1] != r:
                seen.append(r)
        if n < t:
            break
        ims.append(Image.open(g.shot(f"r{k}_{t}", 2)).resize((200, 240)))
        n += 2
    print("R", k, "ok" if n >= t else "crashes", " ".join(r.to_bytes(4, "little").hex() for r in seen[:9]), "low", g.read_bytes(0x3F3C54 + g.read(0x3F3C54 + 0xE41, "u8") * 188, 4).hex(), flush=True)
    if n < t:
        ims += [Image.new("RGB", (200, 240))] * (len(at) - len(ims) % len(at)) if len(ims) % len(at) else []
im = Image.new("RGB", (200 * 8, 240 * ((len(ims) + 7) // 8)))
for i, p in enumerate(ims):
    im.paste(p, (200 * (i % 8), 240 * (i // 8)))
im.save(f"out/aat/rout_{g.tag}.png")
os._exit(0)
