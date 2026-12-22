"""Which words does each scheduler task change per run? Finds per-run accumulators (counters, fades, cameras).

    taskdiff.py <state> <keys or -> [warmup frames=40] [steps=4] [vtable: only this task, all its values]

Original game, no codes. For each task (vtable), lists the words it changed in every one of the steps, with the
values after each run. Regular sequences (+1, -1, constant step) are what runs too fast when a task runs more
often than 20 times a second.
"""
import sys
sys.path.insert(0, "tools")
import numpy as np  # noqa: E402
from ds import Emu  # noqa: E402

LO, HI = 0x02100000, 0x023E0000
e = Emu("roms/Spider-Man Friend or Foe.nds")
e.load_state(sys.argv[1])
keys = [] if sys.argv[2] == "-" else sys.argv[2].split("+")
warm = int(sys.argv[3]) if len(sys.argv) > 3 else 40
steps = int(sys.argv[4]) if len(sys.argv) > 4 else 4
only = int(sys.argv[5], 16) if len(sys.argv) > 5 else None
snap = lambda: np.frombuffer(bytes(e.mem.unsigned[LO:HI]), dtype="<i4").copy()  # noqa: E731
for _ in range(warm):
    e.step(keys)
cur, runs = {}, {}


def before(em):
    vt = em.read(em.regs()["r0"])
    if only in (None, vt):
        cur["vt"], cur["s"] = vt, snap()


def after(em):
    if "s" in cur:
        s = snap()
        idx = np.nonzero(s != cur.pop("s"))[0]
        runs.setdefault(cur["vt"], []).append({int(i): int(s[i]) for i in idx})


e.on_exec(0x02093570, before)
e.on_exec(0x02093574, after)
while not runs or max(len(r) for v, r in runs.items() if v != 0x02109A84) < steps:
    e.step(keys)
for vt, rs in runs.items():
    common = set(rs[0]).intersection(*rs[1:])
    print(f"== task vt {vt:08X}: {len(rs)} runs, changed words per run {[len(r) for r in rs]}, in every run {len(common)}")
    out = []
    for i in sorted(common):
        v = [r[i] for r in rs]
        d = [b - a for a, b in zip(v, v[1:])]
        if only:
            out.append(f"  {LO + 4 * i:08X} {v}")
        elif len(set(d)) == 1 and abs(d[0]) < 0x20000:
            out.append(f"  {LO + 4 * i:08X} step {d[0]:+d} from {v[0]}")
    print("\n".join(out[:40] if not only else out))
