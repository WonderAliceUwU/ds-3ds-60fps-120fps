"""The original and the 120 fps codes in WideMelon 120's core on the computer, compared.

    HOST=<host binary> .venv/bin/python games/nsmb120/notes/host_checks.py memory   [level ...]
    HOST=<host binary> .venv/bin/python games/nsmb120/notes/host_checks.py pictures [level ...]
    HOST=<host binary> .venv/bin/python games/nsmb120/notes/host_checks.py buttons  [level ...]

HOST is widemelon-120/tools/host, built from a copy of that repo with host_checks.diff (this folder) applied:
    patch -p1 < host_checks.diff
It adds keys by game step instead of by time, writes to memory, a sum of every 4 KB of RAM at the top of the game's main
loop, raw pictures, and a count of the divisions that are read before they are ready.

A level is world.stage.area from 0, as the game counts them (0.0.0 is 1-1); without any, a few of each kind. Their states
are made in out/nsmb120/ from the ROM's .sav, a save whose first file can open the map: the level loader is told to
load another level. Options in the environment: ARM9X (4) processor speed, SEED (1), SECS (3), JOBS (4), and
OFF=1: the codes are on but the screen stays at 60 Hz.

memory    random keys, the same in both. All of RAM must be equal at every step, except SKIP. An unequal step that comes
          up to 3 steps after an early division is the game's own fault, see "Lessons" in GAME.md: the original against
          itself at another ARM9X (OTHER=2) shows it as well.
pictures  half a second. Every picture of the original must be in the 120 run, pixel by pixel; and the pictures between
          two of them: pixels further than 40 of 255 from everything within 6 pixels in both neighbours ("strange").
buttons   milliseconds from a press to the start of the first picture that differs from a run without it: right, A (jump)
          and Y (X and Y come through the other processor; pressed while walking), in 8 moments 2.1 ms apart. "map" is a
          place too. What is not explained is what came later than in the original."""
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

ROOT = os.path.abspath(__file__ + "/../../../..")
ROM = os.path.join(ROOT, "roms", "New Super Mario Bros.nds")
OUT = os.path.join(ROOT, "out", "nsmb120")
CODES = os.path.join(ROOT, "games", "nsmb120", "codes.txt")
HOST = os.path.abspath(os.environ.get("HOST") or sys.exit("set HOST to the host binary (see the top of this file)"))
SPEED = os.environ.get("ARM9X", "4")
SEED, SECS, JOBS = (float(os.environ.get(k, v)) for k, v in (("SEED", 1), ("SECS", 3), ("JOBS", 4)))
SAMPLE = "0.0.0 0.1.0 0.3.0 1.3.0 1.7.0 2.6.0 3.0.0 4.8.0 6.2.0 7.0.0 7.1.0 7.10.0".split()
# The beat of the music makes enemies hop and is not tied to the steps: two runs of the original differ. It is held still.
NOBEAT = "0.01:204DBE8:E3A00000"
# sound buffers and the driver's state, this patch, the draw list and its nodes, the 3D and sprite buffers to send
SKIP = [(0x02087600, 0x02088900), (0x02000B84, 0x02001000), (0x020019C0, 0x02003000), (0x0208FB00, 0x02098000), (0x021C8488, 0x022894A0),
        (0x023D8000, 0x02400000)]
SKIP += [(a, a + 4) for a in (0x200B8C8, 0x200BED4, 0x200C32C, 0x200C7D4, 0x200CE10, 0x200D2A4, 0x2019864, 0x20198C4,
                              0x204D5EC, 0x2004F18, 0x2008324, 0x2005188, 0x20234F8, 0x2023C78, 0x2023C7C)]       # instructions the codes replace


def host(args, codes=False, speed=SPEED):
    env = dict(os.environ, ARM9X=speed, REP="1000", REFRESH="0" if codes and not os.environ.get("OFF") else "1",
               LLVM_PROFILE_FILE=os.devnull)
    p = subprocess.run([HOST, ROM] + args + (["--codes", CODES] if codes else []), env=env, capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout[-500:] + p.stderr[-500:])


def branch(at, to):
    return 0xEA000000 | (to - at - 8) >> 2 & 0xFFFFFF


def state(level):
    """A state some seconds into the level, made with the original game."""
    if level == "map":
        return os.path.join(OUT, "map.mln")
    f, m = os.path.join(OUT, f"{level}.mln"), os.path.join(OUT, "map.mln")
    if os.path.exists(f):
        return f
    # a small piece of code at 0x02002F00, called by the level loader, that changes the world, stage and area
    world, stage, area = map(int, level.split("."))
    code = [0xE3A02000 | world, 0xE3A03000 | stage, 0xE3A0C000 | area, 0xE5CDC000, 0xE92D43F0]
    pokes = [(0x02002F00 + 4 * i, w) for i, w in enumerate(code + [branch(0x02002F14, 0x02006970)])]
    pokes = ",".join(f"0.1:{a:X}:{w:X}" for a, w in pokes + [(0x0200696C, branch(0x0200696C, 0x02002F00))])
    host(["--state-in", m, "--secs", "10.1", "--keys", "0.5:10:.2,2.5:1:.15", "--poke", pokes + ",5:200696C:E92D43F0",
          "--state-out", f], speed="1")
    return f


def keys(seed, steps=4000):
    r, t, k = random.Random(seed), 2, []
    while t < steps:
        n = r.choice([8, 15, 25, 40, 60])
        m = r.choice([0x10] * 6 + [0x20, 0, 0x80, 0x40]) | r.choice([0, 0x800, 0x800]) | (r.random() < .55)
        k.append(f"{t}:{m:X}:{n}")
        t += n + r.choice([0, 1, 3])
    return ",".join(k)


def unset(ram, address):
    """Is it the +0x264 of an object (or the player)? The game never sets it: it holds whatever the stack held."""
    at = address - 0x264 - 16
    return ram[at - 0x02000000:][:2].tobytes() == b"DU"      # the heap's header of a block in use


def memory(level, seed):
    def run(new, skip, step=None):
        f = os.path.join(OUT, f"{level}_{new}.sums")
        other = new and os.environ.get("OTHER")
        host(["--state-in", state(level), "--skeys", keys(seed), "--secs", str(SECS), "--poke", NOBEAT, "--steps", f,
              "--skip", ",".join(f"{a:x}-{b:x}" for a, b in skip)] + (["--stepram", str(step)] if step is not None else []),
             new and not other, other or SPEED)
        sums = np.fromfile(f, "<u4").reshape(-1, 1026)
        os.remove(f)
        if step is None:
            return sums
        ram = np.fromfile(f + ".ram", "u1")
        os.remove(f + ".ram")
        return ram

    skip = list(SKIP)
    for _ in range(8):
        a, b = (run(new, skip) for new in (0, 1))
        n = min(len(a), len(b))
        a, b = a[:n], b[:n]
        bad = np.nonzero((a[:, 2:] != b[:, 2:]).any(1))[0]
        early = np.nonzero(a[:, 1] + b[:, 1])[0]
        rest = [s for s in bad if not any(0 <= s - e <= 3 for e in early)]
        if not rest:
            break
        x, y = (run(new, skip, a[rest[0], 0]) for new in (0, 1))
        words = [0x02000000 + 4 * int(w) for w in np.nonzero(x.view("<u4") != y.view("<u4"))[0]]
        more = [(w, w + 4) for w in words if not any(l <= w < h for l, h in skip) and unset(x, w)]
        if not more:
            break
        skip += more
    line = f"{level:8} steps {n}, equal {n - len(bad)}"
    if len(bad):
        pages = [f"{0x02000000 + 4096 * int(p):08X}" for p in np.nonzero(a[bad[0], 2:] != b[bad[0], 2:])[0][:4]]
        line += f"; first unequal {bad[0]} in {' '.join(pages)}; after an early division {len(bad) - len(rest)}"
    return line, n, len(bad), len(rest)


def near(x, f):
    for ax in (0, 1):
        x = f.reduce([np.roll(x, k, ax) for k in range(-6, 7)])
    return x


def pictures(level, seed):
    runs = []
    for new in (0, 1):
        f = os.path.join(OUT, f"{level}_{new}.clip")
        host(["--state-in", state(level), "--skeys", keys(seed), "--secs", "3.55", "--poke", NOBEAT, "--clipout", f,
              "--clip", "2.98:3.53" if new else "3:3.5"], new)
        p = np.fromfile(f, np.dtype([("t", "<f8"), ("p", "<u4", (384, 256))]))["p"][:, :192]
        os.remove(f)
        runs.append(np.stack([p >> 16 & 255, p >> 8 & 255, p & 255], -1).astype(np.int16))
    a, b = runs
    where = []
    for x in a:
        k = [i for i in range(len(b)) if (x == b[i]).all()]
        where.append(k[0] if k else None)
    strange = []
    for i, j in zip(where, where[1:]):
        if i is None or j is None or j - i != 2:
            continue
        low = np.minimum(near(b[i], np.minimum), near(b[j], np.minimum))
        high = np.maximum(near(b[i], np.maximum), near(b[j], np.maximum))
        strange.append(int((np.maximum(low - b[i + 1], b[i + 1] - high).max(-1) > 40).sum()))
    moves = [sum((x != y).any() for x, y in zip(r, r[1:])) for r in runs]
    missing = where.count(None)
    return (f"{level:8} original's pictures {len(a)}, exact {len(a) - missing}; changes {moves[0]}/{len(a) - 1}, at 120 "
            f"{moves[1]}/{len(b) - 1}; strange pixels at most {max(strange, default=0)}"), len(a), missing, missing


def buttons(level, seed):
    def run(new, press, name):
        f = os.path.join(OUT, f"{level}_{new}_{name}.clip")
        host(["--state-in", state(level), "--secs", "1.15", "--keys", press, "--poke", NOBEAT, "--clipout", f,
              "--clip", "0.95:1.14"], new)
        a = np.fromfile(f, np.dtype([("t", "<f8"), ("p", "<u4", (384, 256))]))
        os.remove(f)
        return a["t"], a["p"][:, :192]

    out, times = [], {}
    for what, held, mask in (("right", "5:1:.1", "10"), ("A", "5:1:.1", "1"), ("Y", "0.2:10:3", "800")):
        if level == "map" and what != "right":
            continue
        for new in (0, 1):
            base, ms = run(new, held, what)[1], []
            for i in range(8):
                at = 1 + i / 480
                t, p = run(new, f"{held},{at:.5f}:{mask}:.3", what)
                d = np.nonzero((p != base).any((1, 2)))[0]
                ms.append(1000 * (t[d[0]] - at) if len(d) else float("nan"))
            times[new] = ms
        if np.isnan(times[0]).all() and np.isnan(times[1]).all():
            out.append(f"{level:8} {what:6} changes nothing here: 0")
            continue
        late = sum(b > a + .1 for a, b in zip(times[0], times[1]))
        out.append(f"{level:8} {what:6} original {np.mean(times[0]):5.1f} ({min(times[0]):.0f}-{max(times[0]):.0f}), at 120 "
                   f"{np.mean(times[1]):5.1f} ({min(times[1]):.0f}-{max(times[1]):.0f}); later than the original: {late}")
    return "\n".join(out), 16 * len(out), 0, sum(int(x.split()[-1]) for x in out)


if __name__ == "__main__":
    checks = {f.__name__: f for f in (memory, pictures, buttons)}
    if len(sys.argv) < 2 or sys.argv[1] not in checks:
        sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True)
    levels = sys.argv[2:] or SAMPLE
    if not os.path.exists(os.path.join(OUT, "map.mln")):
        host(["--save", ROM[:-3] + "sav", "--secs", "19", "--keys", "8:8:.1,11:1:.1,14:1:.1", "--state-out",
              os.path.join(OUT, "map.mln")], speed="1")
    with ThreadPoolExecutor(int(JOBS)) as pool:
        rows = list(pool.map(checks[sys.argv[1]], levels,
                             [int(SEED) * 1000 + i for i in range(len(levels))]))
    print("\n".join(r[0] for r in rows))
    print(f"{sum(r[1] for r in rows)} in all, {sum(r[2] for r in rows)} unequal, {sum(r[3] for r in rows)} not explained")
