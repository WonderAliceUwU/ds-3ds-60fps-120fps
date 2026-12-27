"""Do things from a state and look: go.py STATE "w60 T160,60,6 w100 ! A6 w30 !name" [--save NAME]    (! = picture; all go to one sheet)"""
import os
import sys

sys.path.insert(0, "games3ds/aat/notes")
from PIL import Image
from aat import AAT


def do(g, script, name="go"):
    pics = []
    for w in script.split():
        c, r = w[0], w[1:]
        if c == "w":
            g.go(int(r))
        elif c == "T":
            x, y, n = map(int, r.split(","))
            g.touch = (x, y)
            g.go(n)
            g.touch = None
        elif c == "P":  # poke: Paddr:value:size
            a, v, n = r.split(":")
            g.write(int(a, 16), int(v, 16), int(n))
        elif c == "!":
            p = g.shot(f"{name}{len(pics)}")
            pics.append(Image.open(p))
            print(len(pics) - 1, g.places())
        else:
            k = w.rstrip("0123456789")
            g.go(int(w[len(k):] or 4), k)
    if pics:
        n = min(6, len(pics))
        im = Image.new("RGB", (400 * n * 3 // 4, 360 * ((len(pics) + n - 1) // n)))
        for i, p in enumerate(pics):
            im.paste(p.resize((300, 360)), (300 * (i % n), 360 * (i // n)))
        im.save(f"{g.dir}/{name}.png")
        print(f"{g.dir}/{name}.png")


if __name__ == "__main__":
    a = sys.argv
    g = AAT(os.environ.get("TAG", "go"))
    g.load(f"out/aat/{a[1]}.st")
    g.go(10)
    do(g, a[2])
    if "--save" in a:
        g.go(5)
        g.save_state(f"out/aat/{a[a.index('--save') + 1]}.st")
    sys.stdout.flush()
    os._exit(0)
