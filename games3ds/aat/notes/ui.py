"""Open lower screens by writing their number (table in GAME.md).   ui.py STATE 16,18.1,... [save]   sheet in out/aat/ui<STATE>/, states out/aat/ui<number>.st"""
import os
import sys

sys.path.insert(0, "games3ds/aat/notes")
from PIL import Image
import survey
from aat import AAT

LOW = 0x3F3C54  # entries of 188 bytes, first byte = which (table 0x27333C, 30); +0xE41 = index of the one in use
if __name__ == "__main__":
    st, ks = sys.argv[1], sys.argv[2].split(",")
    g, ims = AAT(os.environ.get("TAG", "ui" + st)), []
    for k in ks:
        g.load(f"out/aat/{st}.st")
        e = LOW + g.read(LOW + 0xE41, "u8") * 188
        was = g.read_bytes(e, 6).hex()
        if k != "-":
            v = [int(x) for x in k.split(".")]
            for j in range(4):
                g.write(e + j, v[j] if j < len(v) else 0, 1)
        try:
            if not all(survey.alive(g) for _ in range(90)):
                print("UI", st, k, "crashes here", flush=True)
                continue
            now = g.read_bytes(LOW + g.read(LOW + 0xE41, "u8") * 188, 6).hex()
            if len(sys.argv) > 3:
                g.save_state(f"out/aat/ui{v[0]}{st}.st")
            ims.append(Image.open(g.shot(f"u{k}")).resize((200, 240)))
            print("UI", st, k, was, now, g.places()[-60:-40], flush=True)
        except Exception as x:
            print("UI", k, "stopped", x, flush=True)
            break
    if ims:
        im = Image.new("RGB", (200 * min(8, len(ims)), 240 * ((len(ims) + 7) // 8)))
        for i, p in enumerate(ims):
            im.paste(p, (200 * (i % 8), 240 * (i // 8)))
        im.save(f"out/aat/ui_{g.tag}.png")
    os._exit(0)
