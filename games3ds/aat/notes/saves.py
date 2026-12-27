"""Save in the middle of an episode and continue after a new power on, with the mod installed, on the bench's own SD card.   saves.py GAME(1-3) orig|patch"""
import glob
import hashlib
import os
import shutil
import subprocess
import sys

sys.path.insert(0, "games3ds/aat/notes")
from PIL import Image
from aat import AAT, IPS

n, mode = int(sys.argv[1]), sys.argv[2]
tag = f"sav{n}{mode}"
STEP, LOW = 0x3B1A28, 0x3F3C54
if len(sys.argv) == 3:
    shutil.rmtree(f"out/aat/save_{tag}", ignore_errors=True)
    for ph in ("save", "load"):
        subprocess.run([sys.executable, __file__, str(n), mode, ph])
    a = [Image.open(f"out/aat/{tag}{ph}.png") for ph in ("save", "load")]
    im = Image.new("RGB", (max(x.width for x in a), 480))
    [im.paste(x, (0, 240 * k)) for k, x in enumerate(a)]
    im.save(f"out/aat/{tag}.png")
    os._exit(0)
g = AAT(tag, ips=IPS if mode == "patch" else None, fps=120 if mode == "patch" else 60)
g.draw(False)
ims, path = [], []


def note(name):
    ims.append(Image.open(g.shot(name)).resize((200, 240)))
    path.append(f"{name}: game {g.read(0x2B45C0)} routine {g.read_bytes(STEP + 8, 2).hex()} scenario {g.read(STEP + 0x89, 'u8')} message {g.message():x}")


g.go(1400)
g.go(6, "A")
g.go(200)
for _ in range(n - 1):
    g.go(6, "RIGHT")
    g.go(120)
note("title")
def press(k, name, wait=240):
    g.go(6, k)
    g.go(wait)
    note(name)


if sys.argv[3] == "save":  # START does nothing in the first scenes: go to an investigation
    press("A", "episodes")
    g.jump(*{1: (24, 0x80), 2: (5, 0x80), 3: (9, 0x80)}[n], fresh=True)
    g.go(400)
    for i in range(60):
        g.go(6, "A")
        g.go(24)
        if g.read(LOW + g.read(LOW + 0xE41, "u8") * 188, "u8") == 5:
            break
    g.go(300)
    note("scene")
    press("START", "START")
    press("LEFT", "LEFT", 60)
    press("A", "yes")
    press(None, "after")
    press("A", "A")
else:
    press("A", "A")
    press("A", "A")
    press(None, "after")
f = sorted(x for x in glob.glob(f"out/aat/save_{tag}/save/**/*", recursive=True) if "/title/" in x and "/data/" in x and os.path.isfile(x))
print("SAVE", n, mode, sys.argv[3], " | ".join(path), "| files", [(os.path.basename(x), os.path.getsize(x), hashlib.md5(open(x, "rb").read()).hexdigest()[:8]) for x in f])
im = Image.new("RGB", (200 * len(ims), 240))
for i, p in enumerate(ims):
    im.paste(p, (200 * i, 0))
im.save(f"out/aat/{tag}{sys.argv[3]}.png")
sys.stdout.flush()
os._exit(0)
