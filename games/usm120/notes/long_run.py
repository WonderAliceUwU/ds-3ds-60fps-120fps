"""Ten minutes of random buttons and touches from power-on, with the codes on (or without: ORIGINAL=1).

    .venv/bin/python games/usm120/notes/long_run.py [seed] [seconds]

Prints every minute: logic steps, new pictures a second, the longest still picture and whether the caves are intact.
The save file is only read into memory."""
import os
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ctypes
import zlib

import bench120 as b
import wm

seed, secs = int((sys.argv + ["1"])[1]), int((sys.argv + ["", "600"])[2] or 600) if len(sys.argv) > 2 else 600
codes = not os.environ.get("ORIGINAL")
m = wm.M("usm120", 2 if codes else 1, 4, None, codes)
n = [0]
cb = b.CALLBACK(lambda pc, regs: n.__setitem__(0, n[0] + 1))
wm.exec_on(0x02000D2C)
b.L.wm_cb(ctypes.cast(cb, ctypes.c_void_p))
last, still, longest, new, dead, mark, caves = None, 0, 0, 0, 0, 0, None
for i, _ in enumerate(b.play(m, b.chance(seed, secs * 60))):
    if i % 60 == 0:
        wm.events()
    q = m.screens()
    if last is not None and (q != last).any():
        still, new = 0, new + 1
    else:
        still += 1
    longest, last = max(longest, still / m.now / 60), q
    dead = dead + 1 if m.regs()[15] >> 8 == 0xFFFF01 else 0
    if m.t >= mark + 60:
        mark += 60
        c = zlib.crc32(m.ram[0x3EB000:0x3EC590].tobytes())
        nodes, misses = m.r(0x023E400C), m.r(0x023E4054)
        print(f"{'codes' if codes else 'original'} seed {seed}, {mark:4} s: steps {n[0]}, new pictures a second {new / 60:.0f}, "
              f"longest still {longest:.1f} s, caves {'same' if caves in (None, c) else 'CHANGED'}, nodes {nodes}, misses {misses}, "
              f"level {m.r(0x02143928)}{', ABORT' if dead > 60 else ''}", flush=True)
        caves, n[0], new, longest = c, 0, 0, 0
