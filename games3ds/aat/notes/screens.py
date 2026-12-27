"""Finds the game's own ways into its lower screens: goes through the messages with the original and a bot, and keeps the first state of
every (game, routine, lower screen).   screens.py all SET [JOBS] [STEPS] | screens.py report      states out/aat/scr/<game>_<routine>_<screen>.st, pictures beside"""
import glob
import os
import shutil
import sys

sys.path.insert(0, "games3ds/aat/notes")
import pool
import survey
OUT, LOW = "out/aat/scr", 0x3F3C54


def key(g, gm, sc):
    low = g.read(LOW + g.read(LOW + 0xE41, "u8") * 188, "u8")
    r = g.read_bytes(survey.COUNT + 8, 2)
    return f"{gm}{'e' if gm == 1 and sc > 16 else ''}_{r[0]:02d}.{r[1]:02d}_{low:02d}"


def run(which, todo, steps):
    from aat import AAT
    g = AAT(f"sc{os.getpid()}")
    for i in todo:
        gm, sc, m = survey.places(which)[i]
        pool.at(i)
        g.load(f"out/aat/episel{gm}.st")
        g.bot(41)
        if not survey.enter(g, gm, sc, m, 1):
            continue
        was, since = None, 0
        for _ in range(steps):
            if not survey.alive(g):
                break
            k = key(g, gm, sc)
            since = since + 1 if k == was else 0
            was = k
            f = f"{OUT}/{k}"
            if since == 25 and not os.path.exists(f + ".txt"):  # it stays there: not a way through
                open(f + ".txt", "w").write(f"{gm}.{sc}.{m}\n")
                g.shot("a", 3)
                shutil.copy(f"{g.dir}/a.png", f + ".png")
                g.write(0x10173C, 0xEB000000 | ((0x102074 - 0x10173C - 8) >> 2 & 0xFFFFFF))  # no bot in the state
                g.save_state(f + ".st")
                g.bot(41)
    shutil.rmtree(f"out/aat/save_{g.tag}", ignore_errors=True)
    os._exit(0)


def report():
    from PIL import Image, ImageDraw
    L = sorted(glob.glob(f"{OUT}/*.png"))
    L = [f for f in L if "sheet" not in f]
    im = Image.new("RGB", (200 * 8, 250 * ((len(L) + 7) // 8)))
    for i, f in enumerate(L):
        im.paste(Image.open(f).resize((200, 240)), (200 * (i % 8), 250 * (i // 8)))
        ImageDraw.Draw(im).text((200 * (i % 8), 250 * (i // 8) + 239), os.path.basename(f)[:-4], fill="white")
    im.save(f"{OUT}/sheet.png")
    print(len(L), " ".join(os.path.basename(f)[:-4] for f in L))


if __name__ == "__main__":
    a = sys.argv
    os.makedirs(OUT, exist_ok=True)
    if a[1] == "run":
        run(a[2], [int(x) for x in a[4].split(",")], int(a[3]))
    if a[1] == "all":
        n, k = int(a[3]) if len(a) > 3 else 4, a[4] if len(a) > 4 else "900"
        pool.run(lambda L: [sys.executable, __file__, "run", a[2], k, ",".join(map(str, L))], len(survey.places(a[2])), n)
    report()
