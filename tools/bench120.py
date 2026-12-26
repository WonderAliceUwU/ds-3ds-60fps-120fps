"""Test bench for 120 fps codes: the original at 60 Hz against the codes at 120 Hz in WideMelon 120's core (tools/wm.py).

    B=".venv/bin/python tools/bench120.py"
    $B nsmb120 state   map "_*600 START*6 _*200 A*6 _*300" [--from S] [--poke ADDR:VALUE,...] [--at N]   make a state (and its picture)
    $B nsmb120 look    map "RIGHT*60 A*10"        the same buttons on both, side by side in one image
    $B nsmb120 rate    map "RIGHT*120"            new pictures a second of each screen: original, codes at x4, x2, x1
    $B nsmb120 same    map "RIGHT*120"            does every picture of the original appear with the codes, pixel by pixel?
    $B nsmb120 shake   map "RIGHT*120"            layers, sprites and 3D against each other in the pictures in between
    $B nsmb120 delay   map RIGHT  (or 128,96)     milliseconds from a press to the first picture that shows it
    $B nsmb120 logic   map 1 2 3                  all of RAM at every step, same random buttons (one run per seed)
    $B nsmb120 random  map 1 2 3 [--secs 60]      random buttons and touches: freezes, lost steps, flashes, falls to 60
    $B nsmb120 gl      map "RIGHT*120"            the same with OpenGL, as on the device (build.sh --gl; macOS)
    $B nsmb120 all     map level1 boss ...        rate, same, shake, logic and random in each state, in parallel; one table

Buttons: "RIGHT+B*30" = held for 30/60 s, "128,96*4" = touch, "_*60" = nothing. States: out/<game>/st/. Save them with the
codes OFF, or they carry the patch in memory. Options: --arm9 4, --secs 20, --jobs 4,
and for `logic` --self 2: the original against itself at ARM9 x2, to tell the game's own differences from the codes'.

What each game has to say, in game.json:
    "bench": {"step": "02004EC8",           an instruction that runs once per step of the logic (top of the main loop)
              "native": 60,                 steps a second of the original: 60, 30 or 20
              "skip": ["02087600-02088900"],     memory that may differ (sound, draw lists). Keep it short and say why in GAME.md
              "lead": 1,                    steps that the codes gain while they start (see machine); 0 if left out
              "fix": ["0204DBE8:E3A00000"]}      writes to hold still what differs between two runs of the original itself
`logic` leaves out what the codes themselves write. A number is not a verdict: look at the image of what it reports."""
import argparse
import ctypes
import os
import random
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wm  # noqa: E402
from wm import CALLBACK, Game, L, M, sheet  # noqa: E402

COMMANDS = "state look rate same shake delay logic random gl all".split()


def script(s):
    """[(buttons, touch)] for every 1/60 s."""
    out = []
    for item in s.split():
        k, _, n = item.partition("*")
        t = tuple(map(int, k.split(","))) if "," in k else None
        out += [(0 if t else wm.keys(k), t)] * int(n or 1)
    return out


def chance(seed, n):
    """Random play that gets somewhere: moves, holds, taps, touches, and Start now and then. The same for the same seed."""
    r, out = random.Random(seed), []
    while len(out) < n:
        c, left, k, t = r.random(), r.choice((4, 8, 20, 40)), 0, None
        if c < .62:
            k = wm.keys("+".join(set(r.choices(["RIGHT", "RIGHT", "UP", "LEFT", "DOWN", "A", "B", "X", "Y", "L", "R"], k=r.choice((1, 2, 3))))))
        elif c < .76:
            t, left = (r.randrange(8, 248), r.randrange(8, 184)), r.choice((4, 12))
        elif c < .80:
            k, left = wm.KEY["START"], 4
        out += [(k, t)] * left
    return out[:n]


def pairs(items):
    return [tuple(int(x, 16) for x in i.split(":")) for i in items]


def machine(g, codes, state, a, before=None):
    """The original at 60 Hz, or with the codes at 120. Both with the same processor speed, unless --arm9 0 (automatic)."""
    m = M(g, 2 if codes else 1, a.arm9, state, (a.codes or True) if codes else None)
    for at, v in pairs(g.bench.get("fix", [])):
        m.w(at, v)
    if before:
        before(m)
    # The codes go in, and the game asks for 120 Hz. "lead": steps that the codes gain on the original until then.
    m.f(n=4 * 2 if codes else 4 + g.bench.get("lead", 0))
    if codes and m.now != 2:
        print("  WARNING: the codes do not ask for 120 Hz here")
    return m


def play(m, seq):
    """Every picture of the script: at 120 Hz, two for each 1/60 s."""
    for k, t in seq:
        for _ in range(m.cfg[0]):
            m.f(k, t)
            yield m


def new_pictures(p):
    return [int(sum((x[s] != y[s]).any() for x, y in zip(p, p[1:]))) for s in (0, 1)]


# --- commands ------------------------------------------------------------------------------------------------------------

def state(g, a):
    m = M(g, 1, 1, a.frm)
    seq, at = script(a.rest[1] if len(a.rest) > 1 else "_"), a.at
    for i, (k, t) in enumerate(seq):
        if i == at:
            for x, v in pairs(a.poke.split(",") if a.poke else []):
                m.w(x, v)
        m.f(k, t)
    m.save(a.rest[0])
    f = os.path.join(g.out, f"{a.rest[0]}.png")
    m.shot(f)
    print(f"{g.state(a.rest[0])}\n{f}")
    return 0


def look(g, a, st, s):
    ims = []
    for codes in (False, True):
        p = [m.screens() for m in play(machine(g, codes, st, a), script(s))]
        ims.append([p[int(i)] for i in np.linspace(0, len(p) - 1, 8)])
    f = os.path.join(g.out, f"look_{st}.png")
    sheet(ims[0] + ims[1], f, 8)
    print(f"{st}: original above, codes below: {f}")
    return 0


def rate(g, a, st, s):
    seq, secs = script(s), len(script(s)) / 60
    keep, res = a.arm9, []
    for codes, x in ((False, 2), (True, 4), (True, 2), (True, 1)):
        a.arm9 = x
        n = new_pictures([m.screens() for m in play(machine(g, codes, st, a), seq)])
        res.append((f"{'codes' if codes else 'original'} x{x}", [round(v / secs) for v in n]))
    a.arm9 = keep
    print(f"{st} rate, new pictures a second (upper, lower): " + "; ".join(f"{n} {v[0]}, {v[1]}" for n, v in res))
    return 0


def same(g, a, st, s):
    o, p = ([m.screens() for m in play(machine(g, c, st, a), script(s))] for c in (False, True))
    keys_ = [[x.tobytes() for x in q] for q in (o, p)]
    last, missing, total, seen = 0, [], 0, None
    for i, x in enumerate(keys_[0]):
        if x == seen or i < 4 or i > len(o) - 8:
            continue
        seen, total = x, total + 1
        hit = next((j for j in range(max(last, 2 * i - 16), min(len(p), 2 * i + 16)) if keys_[1][j] == x), None)
        if hit is None:
            missing.append(i)
        else:
            last = hit
    print(f"{st} same: {total - len(missing)} of {total} pictures of the original appear exactly with the codes; missing at {missing[:12]}")
    if missing:
        ims = []
        for i in missing[:4]:
            near = min(range(max(0, 2 * i - 12), min(len(p), 2 * i + 12)), key=lambda j: (p[j] != o[i]).sum())
            ims += [o[i], p[near], np.where(p[near] != o[i], 0xFFFFFF, 0).astype("<u4")]
        f = os.path.join(g.out, f"same_{st}.png")
        sheet(ims, f, 6)
        print(f"   original, nearest with the codes, difference: {f}")
    return len(missing)


def gl(g, a, st, s):
    """OpenGL, both processor choices as the app makes them. What the plain renderer shows well can still be wrong here."""
    host = os.path.join(wm.ROOT, "out", "wm120", "glhost")
    if not os.path.exists(host):
        raise SystemExit("run tools/wm120/build.sh --gl first")
    seq, items, i = script(s), [], 0
    while i < len(seq):
        j = i
        while j < len(seq) and seq[j] == seq[i]:
            j += 1
        k, t = seq[i]
        if t:
            k = 0x80000000 | t[0] << 8 | t[1]
        if k:
            items.append(f"{.3 + i / 60:.4f}:{k:x}:{(j - i) / 60:.4f}")
        i = j
    pic, end, runs = np.dtype([("t", "<f8"), ("s", "<f8"), ("p", "<u4", (384, 256))]), .3 + len(seq) / 60, []
    for codes in (False, True):
        f = os.path.join(g.out, f"gl_{st}_{int(codes)}.raw")
        r = subprocess.run([host, g.rom, "--secs", str(end + .1), "--state-in", g.state(st), "--keys", ",".join(items), "--clip", f".3:{end}",
                            "--clipout", f] + (["--codes", a.codes or g.codes] if codes else []), capture_output=True, text=True,
                           env=dict(os.environ, REFRESH="0" if codes else "1", ARM9X="0" if codes else "4"))
        if r.returncode:
            raise SystemExit(r.stdout[-300:] + r.stderr[-300:])
        q = np.fromfile(f, pic)
        os.remove(f)
        runs.append((q["t"], q["p"] & 0xFFFFFF, sum("GL error" in x for x in r.stderr.splitlines())))
    (to, o, _), (tc, c, err) = runs
    out, worst = [], 0
    for name, half in (("upper", slice(0, 192)), ("lower", slice(192, 384))):
        O, X = (wm.rgb(q[:, half]).astype(np.int16) for q in (o, c))
        new = sum((x != y).any() for x, y in zip(X, X[1:])) / (tc[-1] - tc[0])
        far = [min((np.abs(X[j] - O[i]).max(-1) > 12).mean() for j in range(max(0, 2 * i - 8), min(len(X), 2 * i + 9))) for i in range(4, len(O) - 5)]
        worst = max(worst, float(np.percentile(far, 95)))
        out.append(f"{name}: {new:.0f} new a second, original's pictures differ by {100 * np.median(far):.2f} % of the pixels (95 %: {100 * np.percentile(far, 95):.2f})")
    print(f"{st} gl: " + "; ".join(out) + f"; GL errors {err}")
    return int(worst > .02 or err > 0)


def places(m):
    """Where every sprite and layer is in this picture. Sprites by tile, palette, shape and order of appearance."""
    o, seen, d = m.oam.view("<u2").reshape(-1, 4), Counter(), {}
    for i in range(256):
        a, b, c = map(int, o[i, :3])
        if a & 0x300 == 0x200:
            continue
        k = (i >> 7, "sprite", c, a >> 13, b >> 14)
        seen[k] += 1
        d[k + (seen[k],)] = (b & 511, a & 255)
    for e, r in enumerate(m.layers()):
        for n in range(4):
            if r[0] >> (8 + n) & 1 and not (e == 0 and n == 0 and r[0] & 8):
                d[(e, "layer", n, 0, 0, 0)] = (-int(r[5 + n]), -int(r[9 + n]))
    return d


def wrap(v, n):
    return (v + n // 2) % n - n // 2


def shake(g, a, st, s):
    """Things that move alike over a step must be displaced alike in each picture in between. Counting new pictures does not see it."""
    m = machine(g, True, st, a)
    p, poly = [], []
    for _ in play(m, script(s)):
        p.append(places(m))
        q, groups = m.polygons(), defaultdict(list)
        for x in q:
            groups[tuple(x[:3])].append(x[3:])
        poly.append({c: (len(v), np.mean(v, 0)) for c, v in groups.items()})
    k = 120 // g.bench.get("native", 60)              # pictures per step
    best = None
    for phase in range(k):                            # which pictures are the real ones: the phase that fits best
        bad, moving, off = [], 0, []
        for j in range(phase + k, len(p) - k, k):
            for h in range(1, k):
                A, B, Z = p[j], p[j + h], p[j + k]
                for ax, n in ((0, 512), (1, 256)):
                    groups = defaultdict(list)
                    for key in B:
                        if key in A and key in Z:
                            q = 8 if key[1] == "layer" else n
                            d, x = wrap(Z[key][ax] - A[key][ax], q), wrap(B[key][ax] - A[key][ax], q)
                            if d and abs(d) < 24:
                                groups[key[0], d].append((x, key))
                                moving += 1
                    for (e, d), v in groups.items():
                        c = Counter(x for x, _ in v)
                        if len(c) > 1:
                            odd = [key[1:3] for x, key in v if x != c.most_common(1)[0][0]]
                            bad.append((j + h, "xy"[ax], f"moves {d}", dict(c), odd[:3]))
                A, B, Z = poly[j], poly[j + h], poly[j + k]
                for q in A:                        # polygons of one texture, as a group: the hardware sorts them again in each picture
                    if q in B and q in Z and A[q][0] == B[q][0] == Z[q][0] and 0 < np.abs(Z[q][1] - A[q][1]).max() < 24:
                        off.append(np.abs(B[q][1] - (A[q][1] + (Z[q][1] - A[q][1]) * h / k)).max())
        r = (len(bad), moving, bad, np.percentile(off, [50, 99]).round(2).tolist() if off else None)
        if best is None or (r[0], r[3] or 0) < (best[0], best[3] or 0):
            best = r
    print(f"{st} shake: {best[1]} moving sprites and layers in pictures in between, {best[0]} groups that disagree {best[2][:3]}"
          + (f"; 3D away from its straight path, px: half under {best[3][0]}, 99 % under {best[3][1]}" if best[3] else ""))
    return best[0]


def delay(g, a, st, key):
    touch = tuple(map(int, key.split(","))) if "," in key else None
    k, res = 0 if touch else wm.keys(key), []
    for codes in (False, True):
        r, n, ms = 2 if codes else 1, 24 * (2 if codes else 1), []

        def run(at):
            m, out = machine(g, codes, st, a), []
            m.f(n=40 * r)
            for i in range(n):
                m.f(k if i >= at else 0, touch if i >= at else None)
                out.append(m.screens())
            return out
        base = run(n)
        for at in range(4 * r, 6 * r):
            d = next((i for i, (x, y) in enumerate(zip(base, run(at))) if (x != y).any()), None)
            ms.append(None if d is None else (d - at + 1) * 1000 / 60 / r)
        ms = [x for x in ms if x is not None]
        res.append(sum(ms) / len(ms) if ms else None)
    print(f"{st} delay {key}: original {res[0] and round(res[0], 1)} ms, codes {res[1] and round(res[1], 1)} ms")
    return int(bool(res[0] and (res[1] is None or res[1] > res[0] + .1)))


def written(path):
    """Ranges that the codes write in main memory (plain writes and blocks), so `logic` can leave them out."""
    w, out, i = wm.words(path), [], 0
    while i < len(w):
        a, v = w[i], w[i + 1]
        kind, at, n = a >> 28, a & 0x0FFFFFFF, 4 if a >> 28 == 0 else 2 if a >> 28 == 1 else 1
        i += 2
        if kind == 0xE:
            n = v
            i += (v + 7) // 8 * 2
        elif kind > 2:
            continue
        if 0x02000000 <= at < 0x02400000:
            out.append((at & ~3, (at + n + 3) & ~3))
    return out


def steps(g, a, st, codes, plan, secs, on_step):
    """Play with the buttons given by STEP, not by time: otherwise the two runs get them in different steps."""
    n, at, it = [0], int(g.bench["step"], 16), []

    def hook(pc, regs):
        on_step(it[0], n[0])
        k, t = plan[min(n[0], len(plan) - 1)]
        L.wm_keys(it[0].p, k, *(t or (-1, -1)))         # the buttons change at the top of the step
        n[0] += 1
    cb = CALLBACK(hook)

    def before(m):                     # steps are counted from the state itself, the same in both runs
        it.append(m)
        wm.exec_on(at)
        L.wm_cb(ctypes.cast(cb, ctypes.c_void_p))
    m = machine(g, codes, st, a, before)
    for _ in range(int(secs * 60 * m.cfg[0])):
        k, t = plan[min(max(n[0] - 1, 0), len(plan) - 1)]
        m.f(k, t)
        wm.events()
    wm.hooks_off()
    return m, n[0]


def logic(g, a, st, seed):
    """With --self N, the original at the ARM9 speed N takes the place of the codes: what differs there is the game's own."""
    if not g.bench.get("step"):
        print(f"{st} logic: game.json has no bench.step, nothing compared")
        return 1
    skip = [tuple(int(x, 16) for x in r.split("-")) for r in g.bench.get("skip", [])] + written(a.codes or g.codes)
    keep = np.ones(0x100000, bool)
    for lo, hi in skip:
        keep[(lo - 0x02000000) // 4:(hi - 0x02000000 + 3) // 4] = False
    plan, secs = [(0, None)] * 8 + chance(seed, 60 * 120), min(a.secs, 20)

    def sums(codes, stop=None):
        out, copy = [], []

        def on_step(m, n):
            x = np.where(keep, m.ram.view("<u4"), 0)
            if stop is None:
                out.append(x.reshape(1024, -1).sum(1, dtype="u8"))
            elif n == stop:
                copy.append(x)
        b = argparse.Namespace(**vars(a))
        if codes and a.itself:
            b.arm9, codes = a.itself, False
        steps(g, b, st, codes, plan, secs, on_step)
        return copy[0] if stop is not None else np.array(out)
    o, p = sums(False), sums(True)
    n = min(len(o), len(p))
    bad = [i for i in range(4, n) if (o[i] != p[i]).any()]
    line = f"{st} logic, seed {seed}: steps {len(o)} and {len(p)}, compared {n - 4}, unequal {len(bad)}"
    if bad:
        x, y = sums(False, bad[0]), sums(True, bad[0])
        d = np.nonzero(x != y)[0]
        line += f"; first at {bad[0]}, {len(d)} words: " + " ".join(f"{0x02000000 + 4 * int(i):08X}={x[i]:X}/{y[i]:X}" for i in d[:6])
        if not a.itself:
            line += "\n   (is it the game's own? the same command with --self 2 compares the original with itself)"
    apart = abs(len(o) - len(p)) > max(3, len(o) * .02)
    if apart:
        line += "\n   NOT the same number of steps in the same time: the game runs at another speed"
    print(line)
    return len(bad) + int(apart)


def random_play(g, a, st, seed):
    small = lambda q: wm.rgb(q).reshape(2, 48, 4, 64, 4, 3).mean((2, 4))
    seq, res, shown = chance(seed, int(a.secs * 60)), [], []
    for codes in (False, True):
        m, count = machine(g, codes, st, a), [0]
        cb = CALLBACK(lambda pc, regs: count.__setitem__(0, count[0] + 1))
        if g.bench.get("step"):
            wm.exec_on(int(g.bench["step"], 16))
            L.wm_cb(ctypes.cast(cb, ctypes.c_void_p))
        last, still, longest, flashes, sec, slow = [], 0, 0, [], [0, 0], []
        for i, _ in enumerate(play(m, seq)):
            q = m.screens()
            w = small(q)
            if last:
                if (q != last[-1][0]).any():
                    still, sec[0] = 0, sec[0] + 1
                else:
                    still += 1
                longest = max(longest, still / m.cfg[0] / 60)
            if len(last) == 2:              # a picture unlike both neighbours while these are alike: shown for one refresh
                for s in (0, 1):
                    x, z = last[0][1][s], w[s]
                    y = last[1][1][s]
                    away, move = min(np.abs(y - x).mean(), np.abs(y - z).mean()), np.abs(x - z).mean()
                    if away > 2 and away > 1.6 * move:
                        flashes.append(round((i - 1) / m.cfg[0] / 60, 2))
                        shown += [last[0][0], last[1][0], q] if codes and len(shown) < 24 else []
            last = (last + [(q, w)])[-2:]
            if (i + 1) % (60 * m.cfg[0]) == 0:
                slow += [sec[0]]
                sec[0] = 0
            if i % 60 == 0:
                wm.events()
        wm.hooks_off()
        res.append((count[0], longest, flashes, slow, m.now))
        final = m.screens()
        res[-1] += (final,)
    (n, l, f, s, _, x), (n2, l2, f2, s2, hz, y) = res
    stuck = [i for i, (u, v) in enumerate(zip(s, s2)) if u >= 55 and v <= u + 3]
    print(f"{st} random, seed {seed}, {a.secs:g} s: steps {n} and {n2}; longest still picture {l:.1f} and {l2:.1f} s; flashes "
          f"{len(f)} and {len(f2)} {f2[:6]}; seconds stuck at 60: {stuck[:10]}; last picture {'equal' if (x == y).all() else f'{int((x != y).sum())} pixels apart'}")
    if shown:
        p = os.path.join(g.out, f"flash_{st}_{seed}.png")
        sheet(shown, p, 6)
        print(f"   before, flash, after: {p}")
    return int(l2 > l + 1) + max(0, len(f2) - len(f)) + int(n and abs(n - n2) > max(3, n * .01)) + len(stuck)


def everything(g, a, states):
    """Each check in its own process, --jobs at a time."""
    walk = a.script or "RIGHT*60 RIGHT+B*40 A*10 _*20 LEFT*40 UP*20 DOWN*20"
    todo = [[c, s, walk] for s in states for c in ["rate", "same", "shake"] + (["gl"] if os.path.exists(os.path.join(wm.ROOT, "out", "wm120", "glhost")) else [])]
    todo += [["logic", s, str(x)] for s in states for x in (1, 2)] + [["random", s, "3"] for s in states]

    def run(t):
        p = subprocess.run([sys.executable, os.path.abspath(__file__), g.name, *t, "--secs", str(a.secs), "--arm9", str(a.arm9)] + (["--codes", a.codes] if a.codes else []), capture_output=True, text=True)
        return t, p.returncode, p.stdout.strip() or p.stderr.strip()[-600:]
    with ThreadPoolExecutor(a.jobs) as ex:
        res = list(ex.map(run, todo))
    for _, code, out in res:
        print(("OK    " if code == 0 else "LOOK  ") + out)
    print(f"{sum(c == 0 for _, c, _ in res)} of {len(res)} without anything to look at. This says nothing of places that have no state.")
    return sum(c != 0 for _, c, _ in res)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("game")
    p.add_argument("command", choices=COMMANDS)
    p.add_argument("rest", nargs="+")
    p.add_argument("--from", dest="frm")
    p.add_argument("--poke")
    p.add_argument("--at", type=int, default=0)
    p.add_argument("--script")
    p.add_argument("--arm9", type=int, default=4)
    p.add_argument("--codes", help="another codes file instead of the game's codes.txt")
    p.add_argument("--self", dest="itself", type=int)
    p.add_argument("--secs", type=float, default=20)
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    g = Game(a.game)
    if a.command == "state":
        bad = state(g, a)
    elif a.command == "all":
        bad = everything(g, a, a.rest)
    elif a.command in ("logic", "random"):
        f = logic if a.command == "logic" else random_play
        bad = sum(f(g, a, a.rest[0], int(x)) for x in a.rest[1:] or ["1"])
    else:
        bad = globals()[a.command](g, a, a.rest[0], a.rest[1] if len(a.rest) > 1 else "_*60")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
