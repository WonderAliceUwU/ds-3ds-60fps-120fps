"""Is the logic the original's? The game's heap at the same instant with the same buttons, word by word.

    HOST=<host binary> .venv/bin/python games/sm2120/notes/same_state.py [scene | level:seed ...]

A scene is one of host_scenes.py, "street:1" is a state with random buttons. A test-only code stops the game between
two steps, before the buttons of the next one are read, and then the memory is copied. (A copy at a fixed time falls in
the middle of a step, at another point in each version, and shows hundreds of false differences.)
Reference: the original at ARM9 x2. At x1 the original itself is late now and then and leaves the others.
Prints the words that differ and how many of them have what the original has one step later (the bones it copies when
it sends the 3D: here that is in the same step),  of the 624,640 in 0x02157CC0-0x023C0000 after each number of steps."""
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
STOP = 0x023E2000       # free: memory left to the ARM7, between the tables of the caves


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
    tag = f"same{os.getpid()}{st}{n}{bool(codes)}{arm9}"
    stop = assemble(STOP, f"ldr r1,=0x{h.STEPS};ldr r1,[r1];ldr r2,={n + first};cmp r1,r2;ldrlo r12,=0x02017590;bxlo r12;"
                          "mrs r1,cpsr;orr r1,r1,#0x80;msr cpsr_c,r1;1: b 1b;.ltorg")
    stop += assemble(0x02000964, f"bl 0x{STOP:X}")
    path = os.path.join(h.OUT, tag + ".txt")
    with open(path, "w") as f:
        f.write((open(codes).read() if codes else "") + "\n" + "\n".join(f"{a:08X} {v:08X}" for a, v in stop) + "\n")
    t = n / 60 + .8
    h.host(tag, t + .1, "--state-in", h.state(st), "--gkeys", keys, "--dump", str(t), codes=path, arm9=arm9,
           refresh="0" if codes else "1")
    dump, = glob.glob(os.path.join(h.OUT, tag + "_*.ram"))
    words = np.fromfile(dump, "<u4")[0x157CC0 // 4:0x3C0000 // 4]
    os.remove(dump)
    os.remove(path)
    return words


def main():
    for name in sys.argv[1:] or list(h.SCENES):
        if ":" in name:
            st, seed = name.split(":")
            keys = buttons(int(seed), 500)
        else:
            st, _, keys = h.SCENES[name][:3]
        t = h.host("same", .05, "--state-in", h.state(st), "--watch", h.STEPS)
        first = int(next(ln for ln in t.splitlines() if ln.startswith("W ")).split()[3])
        jobs = [(st, keys, first, n, c, a) for _, c, a in [("", None, "2")] + VERSIONS for n in STEPS]
        jobs += [(st, keys, first, n + 1, None, "2") for n in STEPS]
        with ThreadPoolExecutor(int(os.environ.get("JOBS", "2"))) as pool:
            r = list(pool.map(lambda j: heap(*j), jobs))
        k = len(STEPS)
        for i, (v, _, _) in enumerate(VERSIONS, 1):
            if os.environ.get("SHOW"):
                for q in range(k):
                    w = np.nonzero(r[q] != r[i * k + q])[0]
                    print("   ", STEPS[q], " ".join(f"{0x02157CC0 + 4 * int(x):X}:{r[q][x]:X}/{r[i * k + q][x]:X}" for x in w[:int(os.environ["SHOW"])]))
            d = [r[q] != r[i * k + q] for q in range(k)]
            late = [int((d[q] & (r[i * k + q] == r[-k + q])).sum()) for q in range(k)]
            print(f"{name:12s} {v:12s} steps {STEPS}: {[int(x.sum()) for x in d]}, as the original one step later: {late}", flush=True)


if __name__ == "__main__":
    main()
