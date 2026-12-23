"""Is the logic the original's? The game's heap at the same instant with the same buttons, word by word.

    HOST=<host binary> .venv/bin/python games/usm120/notes/same_state.py [scene | level:seed ...]

A scene is one of host_scenes.py, or of MENUS below, "football:1" is a level with random buttons. A test-only code stops the game between
two steps, before the buttons of the next one are read, and then the memory is copied. (A copy at a fixed time falls in
the middle of a step, at another point in each version, and shows hundreds of false differences.)
Reference: the original at ARM9 x2. At x1 the original itself is late now and then and leaves the others.
Prints the words that differ of the 622,592 in 0x02160000-0x023C0000 after each number of steps."""
import glob
import os
import random
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import host_scenes as h

sys.path.insert(0, os.path.join(h.ROOT, "tools"))
from asm import assemble  # noqa: E402

STEPS = [int(x) for x in os.environ.get("STEPS", "60,120,180,240,300,360").split(",")]
VERSIONS = [("original x4", None, "4"), ("120 x4", h.CODES, "4"), ("120 x2", h.CODES, "2"), ("120 x1", h.CODES, "1")]
MENUS = {   # name: (state, "step:key mask:steps, ..."). The game's own count of steps stands still in menus: the test counts
    "levels menu": ("slots", "30:1:12,170:10:9,260:20:9,350:20:9,440:40:9"),
    "main menu": ("slots", "30:2:12,150:80:9,190:80:9,230:40:9,270:1:12,400:80:9,440:1:12"),
    "pause": ("suburb", "60:8:9,150:80:9,190:80:9,230:40:9,270:40:9,310:1:9"),
}
COUNT = 0x023E3000
STOP = 0x023E2000       # free: memory left to the ARM7, after the tables of the caves


def buttons(seed, n):
    r, k, t = random.Random(seed), [], 10
    while t < n:
        d, m = r.choice(["10"] * 5 + ["20", "40", "80", "50", "60"]), r.randint(20, 150)
        k.append(f"{t}:{d}:{m}")
        t += m
    t = 30
    while t < n:
        m = r.choice([5, 6, 12, 40])
        k.append(f"{t}:{r.choice(['2'] * 4 + ['1'] * 4 + ['800', '200', '100', '400'])}:{m}")
        t += m + r.randint(4, 36)
    return ",".join(k)


def heap(st, keys, first, n, codes, arm9):
    menu = first is None
    tag = f"same{os.getpid()}{st}{n}{bool(codes)}{arm9}"
    count = f"ldr r2,=0x{COUNT:X};ldr r1,[r2];add r1,r1,#1;str r1,[r2]" if menu else f"ldr r1,=0x{h.STEPS};ldr r1,[r1]"
    stop = assemble(STOP, f"{count};ldr r2,={n + (first or 0)};cmp r1,r2;ldrlo r12,=0x02026DA8;bxlo r12;"
                          "mrs r1,cpsr;orr r1,r1,#0x80;msr cpsr_c,r1;1: b 1b;.ltorg")
    stop += assemble(0x02000D2C, f"bl 0x{STOP:X}")
    path = os.path.join(h.OUT, tag + ".txt")
    with open(path, "w") as f:
        f.write((open(codes).read() if codes else "") + "\n" + "\n".join(f"{a:08X} {v:08X}" for a, v in stop) + "\n")
    t = n / 60 + (3 if menu else .6)        # menus: and the time that pages take to load
    os.environ["GA"] = f"{COUNT:X}" if menu else h.STEPS
    h.host(tag, t + .1, "--state-in", h.state(st), "--gkeys", keys, "--dump", str(t), codes=path, arm9=arm9,
           refresh="0" if codes else "1")
    dump, = glob.glob(os.path.join(h.OUT, tag + "_*.ram"))
    words = np.fromfile(dump, "<u4")[0x160000 // 4:0x3C0000 // 4]
    os.remove(dump)
    os.remove(path)
    return words


def main():
    for name in sys.argv[1:] or list(h.SCENES):
        if name in MENUS:
            st, keys = MENUS[name]
        elif ":" in name:
            st, seed = name.split(":")
            keys = buttons(int(seed), 500)
        else:
            st, _, keys = h.SCENES[name][:3]
        t = h.host("same", .05, "--state-in", h.state(st), "--watch", h.STEPS)
        first = None if name in MENUS else int(next(ln for ln in t.splitlines() if ln.startswith("W ")).split()[3])
        jobs = [(st, keys, first, n, c, a) for _, c, a in [("", None, "2")] + VERSIONS for n in STEPS]
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
            r = list(pool.map(lambda j: heap(*j), jobs))
        k = len(STEPS)
        for i, (v, _, _) in enumerate(VERSIONS, 1):
            print(f"{name:12s} {v:12s} steps {STEPS}: {[int((r[q] != r[i * k + q]).sum()) for q in range(k)]}", flush=True)


if __name__ == "__main__":
    main()
