"""Run any script of the game at any label: places that no scene opens by itself (watching a witness, locks, examinations, game over).

    python games3ds/aa6/notes/enter.py NAME SCENE SCRIPT LABEL "ACTIONS" [30,120]      out/aa6/enter_NAME.png + commands and VBlanks of both

SCENE = number as in survey.py (or a state made with the original), one of the same episode in which the player walks around (it gives the background and the evidence).
SCRIPT = its file without language, e.g. sce01_bg0105_0_00. LABEL = a label of that file (`enter.py -labels SCRIPT` lists them), or
several with VBlanks to wait after each, "L_START:300,L_MNK_START": the start loads the place (SCRIPT/LABEL for one of another file), and without it many labels stop the game.
ACTIONS as in dual.py; the bot presses A for the first 400 VBlanks of the scene. The script player loads the script itself: +0x2EC kind of
script, +0x2F0 number in the list of that kind, +0x2F4 label, and bit 0x100 of +0x218, which is what the game's own jump command writes.
"""
import re
import signal
import struct
import subprocess
import sys

sys.path.insert(0, "games3ds/aa6/notes")
import kinds

LISTS = {0: 8, 1: 0x14, 2: 0x20, 3: 0x2C, 4: 0x38, 5: 0x44, 6: 0x50, 7: 0x5C, 8: 0x68, 11: 0x8C, 12: 0x98, 13: 0xA4}


def labels(script):
    f, o = kinds.romfs.files()
    a, n = o[f"script/_output/_{script}_eng.gmd"]
    f.seek(a)
    d = f.read(n)
    return [x[:-1].decode() for x in re.findall(rb"[A-Z]\w{3,40}\0", d[:-len(kinds.text(d))])]


def find(g, script):
    """(kind, number) of a script in the game's own lists."""
    m = g.read(0x65A1D4) + 0x10B4
    for kind, off in LISTS.items():
        t = g.read(m + off)
        if not t:
            continue
        arr, n = g.read(t + 0x14), g.read(t + 8)
        for i in range(min(n, 2000)):
            e = g.read(arr + 4 * i)
            if e and script.encode() + b"\0" in b"".join(g.read_bytes(q + 8, 48) for q in (g.read(e + 4), g.read(e + 0xC)) if 0x8000000 <= q < 0x10000000):
                return kind, i
    raise SystemExit("not in the lists: " + script)


def enter(g, script, label):
    from series import find as objects
    p = g.read(g.LOG - 4) or max(objects(g, "uScriptPlayer", []), key=lambda q: (g.read(q + 0x218) & 1, q))  # there are two: the one in use
    kind, i = find(g, script)
    g.write_bytes(p + 0x2EC, bytes([kind]))
    g.write(p + 0x2F0, i)
    g.write_bytes(p + 0x2F4, label.encode() + b"\0")
    k = g.read(0x65A1D4) + 0x1038  # locks left: the place that talks of them sets it, and with 0 none is drawn
    if not g.read(k, "u8"):
        g.write_bytes(k, bytes([3]))
    g.write(p + 0x218, g.read(p + 0x218) | 0x101)  # 1 = running: off while the menu of a place waits
    return kind, i


if __name__ == "__main__":
    if sys.argv[1] == "-labels":
        print(*labels(sys.argv[2]))
        sys.exit()
    name, scene, script, label, acts = sys.argv[1:6]
    signal.alarm(240)  # a wrong label can stop the game for good
    from aa6 import AA6
    g = AA6(f"enter_{name}")
    if scene.isdigit():
        T = sorted(kinds.commands())[int(scene)]
        g.load("out/aa6/title.st", 30)
        g.log_script()
        g.jump(int(T[3:5]), int(T[7:10]), int(T[11:15]))
    else:
        g.load(scene, 30)
        g.log_script()
    last = 0
    for v in range(int(sys.argv[7]) if len(sys.argv) > 7 else 500):
        g.step("A" if v > 60 and v - last > 20 and v % 14 < 5 else None)
        if g.events():
            last = v
    for x in label.split(","):
        x, _, wait = x.partition(":")
        print("script", *enter(g, *(x.split("/") if "/" in x else (script, x))))
        last = 0
        for v in range(int(wait or 2)):
            g.step("A" if v - last > 20 and v % 14 < 5 else None)
            if g.events():
                last = v
    st = f"out/aa6/enter_{name}.st"
    g.save_state(st)
    del g
    signal.alarm(0)
    subprocess.run([sys.executable, "games3ds/aa6/notes/dual.py", "enter_" + name, st, acts, *sys.argv[6:7]])
