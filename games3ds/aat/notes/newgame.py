"""Power on with the mod installed as a player does, choose one of the three games, New Game, first episode, and play with A.   newgame.py GAME(1-3) orig|patch [STEPS]"""
import os
import sys

sys.path.insert(0, "games3ds/aat/notes")
from PIL import Image
from aat import AAT, IPS

n, mode, steps = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3600
g = AAT(f"new{n}{mode}", ips=IPS if mode == "patch" else None, fps=120 if mode == "patch" else 60)
g.draw(False)
STEP, PIC = 0x3B1A28, 0x2DF1FC
ims, path = [], []


def note(name):
    ims.append(Image.open(g.shot(name)).resize((200, 240)))
    path.append(f"{name}: game {g.read(0x2B45C0)} routine {g.read_bytes(STEP + 8, 2).hex()} scenario {g.read(STEP + 0x89, 'u8')} message {g.message():x}")


g.go(1400)
g.go(6, "A")
g.go(200)
note("title")
for _ in range(n - 1):
    g.go(6, "RIGHT")
    g.go(120)
note("chosen")
for i in range(3):
    g.go(6, "A")
    g.go(240)
    note(f"a{i}")
cnt, was, late = [0, 0], [g.read(STEP), g.read(PIC)], []


def each():
    now = [g.read(STEP), g.read(PIC)]
    for i in (0, 1):
        cnt[i] += now[i] != was[i]
    was[:] = now


g.each = each
for i in range(steps):
    g.step("A" if i % 40 < 4 else None)
    if i % 600 == 599:
        late.append((round(cnt[0] / 10, 1), round(cnt[1] / 10, 1)))
        cnt[:] = [0, 0]
g.each = None
note("end")
print("NEW", n, mode, "hook", hex(g.read(0x101778)), "| steps, pictures a second in stretches of 10 s:", late, "|", " | ".join(path))
im = Image.new("RGB", (200 * len(ims), 240))
for i, p in enumerate(ims):
    im.paste(p, (200 * i, 0))
im.save(f"out/aat/new{n}{mode}.png")
sys.stdout.flush()
os._exit(0)
