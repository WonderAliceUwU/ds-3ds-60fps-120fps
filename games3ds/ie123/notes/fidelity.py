"""Does a match play like the original? Many short matches per build, from the same states with the same random numbers
at the start and the same touches at the same real time; plays diverge, so averages and their spread are compared.

    [IE_... flags] fidelity.py run <states,...> <seeds> <VBlanks at 60> <build,...> [--jobs 3]     builds: orig, 60, 120
    fidelity.py report [<build> <build>] [--states a,b]

Builds: orig = no mod; 60 = words of the default build; 120 = IE_HZ120=1 IE_INTERP120=1 words, rf core, mult 2 (states
<name>_rf). Nothing is drawn (ie.nodraw). One JSON line per match in out/ie123/fidelity/<build>.jsonl; reruns skip
what is there (delete the file after changing the words).
Only live play counts for speeds and rates (process state 4, 0xB duels apart). Touches: seeded, half of them taps on
the pitch, a third drags, the rest command buttons.
"""
import json
import os
import random
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "..", "..", "..", "out", "ie123", "fidelity")
MUL, INC = 0x5D588B656C078965, 0x269EC3
A = {"1": dict(mgr=0x862210C, tab=0xB40, ball=0x863AD60, clk=0x8639EE0, rng=0x860C468, proc=0x15647F58, delta=0x8609B80, pos=0xC0),
     # IE2: players [[p+0xE8]] (x, y, ...), ball controller [[mgr+0xB7C]]
     "2": dict(mgr=0x857FAF8, tab=0xB80, ball=None, clk=0x8593A88, rng=0x860C468, proc=0x15656858, delta=0x8566468, pos=None)}


def script(seed, n):
    """touch per 1/60 s"""
    r = random.Random(seed)
    out, f = [None] * n, r.randint(0, 30)
    while f < n:
        k = r.random()
        if k < .5:                                  # a tap on the pitch: pass, shot or move
            p = (r.randint(20, 300), r.randint(10, 190))
            out[f:f + 6] = [p] * 6
            f += r.randint(40, 110)
        elif k < .8:                                # a drag: guide a player
            a, b, m = (r.randint(80, 240), r.randint(50, 180)), (r.randint(40, 280), r.randint(20, 200)), r.randint(20, 50)
            out[f:f + m] = [(int(a[0] + (b[0] - a[0]) * i / m), int(a[1] + (b[1] - a[1]) * i / m)) for i in range(m)]
            f += m + r.randint(20, 60)
        else:
            out[f:f + 6] = [r.choice([(50, 220), (270, 220)])] * 6
            f += r.randint(40, 90)
    # duels need an answer: a command button is also tried every 2.5 s
    for g in range(90, n, 150):
        out[g:g + 6] = [(50, 220) if (seed + g // 150) % 3 else (270, 220)] * 6
    return out[:n]


def rolls(a, b, lim=20000):
    n = 0
    while a != b and n < lim:
        a = (a * MUL + INC) & 0xFFFFFFFFFFFFFFFF
        n += 1
    return n if a == b else -1


def match(state, seed, n, build):
    from ie import make_emu, nodraw
    import even120
    w = even120.words("1") if build != "orig" else {}
    m = 2 if build == "120" else 1
    e, g = make_emu(state), A["1"]
    for a, v in w.items():
        if e.host(a):
            e.write(a, v, 4)
    if w:
        e.write(0x42F5A0, 0, 4)
    nodraw(e)
    e.write(g["rng"], random.Random(1000 + seed).getrandbits(32), 4)
    t = e.read(g["mgr"] + g["tab"])
    ps = [e.read(t + 8 + 4 * i) for i in range(22)]
    rd32 = lambda a: e.read(a, "s32")  # noqa: E731
    tch = script(seed, n)
    q = lambda: (e.read(g["proc"] + 0xC, "u8"), e.read(g["proc"] + 0xD, "u8")) if e.host(g["proc"]) else (255, 255)  # noqa: E731
    c = dict(live=0, duel=0, other=0, duels=0, shots3d=0, poss0=0, poss1=0, free=0, changes=0, steals=0, bdist=0., bfly=0, bfast=0.,
             own=0., riv=0., own_run=0, riv_run=0, own_fast=0., riv_fast=0., rolls=0, rolls_duel=0, tackle=0, think=0, hmax=0,
             goals=0, first=0, spread=0., near=0., own_st=0, riv_st=0, clock=0)
    st = q()[0]
    pos = lambda: [(rd32(p + 0xC0) / 4096, rd32(p + 0xC4) / 4096) if p else None for p in ps]  # noqa: E731
    s64 = lambda: e.read(g["rng"]) | e.read(g["rng"] + 4) << 32  # noqa: E731
    stam = lambda: [e.read(p + 0x94, "s16") if p else 0 for p in ps]  # noqa: E731
    P, S, R, clk, owner, last, B = pos(), stam(), s64(), rd32(g["clk"]), -1, -1, None
    codes, prev_code, tl = {}, [None] * 22, []
    for f in range(n):
        e.touch = tch[f]
        for _ in range(m):
            e.step(None)
        s = q()[0]
        if s != st:
            c["duels"] += s == 0xB
            c["shots3d"] += s == 0 and st in (5, 4, 0xB, 0xD, 1)
            c["goals"] += s == 0x3C
            tl.append((f, s))
        live = s == 4 and st == 4
        c["live" if live else "duel" if s == 0xB else "other"] += 1
        if f % 2:                                   # everything else once per 1/30 s: what the original updates at
            if live:
                N, b = pos(), [rd32(g["ball"] + 4 * i) / 4096 for i in range(3)]
                for i, (x, y) in enumerate(zip(P, N)):
                    if x and y:
                        d = ((x[0] - y[0]) ** 2 + (x[1] - y[1]) ** 2) ** .5
                        if d < 12:                  # not a repositioning
                            k = "own" if i < 11 else "riv"
                            c[k] += d
                            c[k + "_run"] += d > 1.
                            c[k + "_fast"] = max(c[k + "_fast"], d)
                o = e.read(g["ball"] + 0x48, "s32")
                o = o if 0 <= o < 22 else -1
                if B:
                    d = ((B[0] - b[0]) ** 2 + (B[1] - b[1]) ** 2) ** .5
                    if d < 40:
                        c["bdist"] += d
                        c["bfast"] = max(c["bfast"], d)
                c["bfly"] += b[2] > 1
                c["hmax"] = max(c["hmax"], b[2])
                c["poss0" if 0 <= o < 11 else "poss1" if o >= 0 else "free"] += 1
                if o != owner and o >= 0:
                    c["changes"] += 1
                    c["steals"] += last >= 0 and (last < 11) != (o < 11)
                    last = o
                owner = o
                for i, p in enumerate(ps):
                    if p:
                        k = e.read(p + 0xFC, "u16")
                        if k != prev_code[i]:
                            key = ("o" if i < 11 else "r") + str(k)
                            codes[key] = codes.get(key, 0) + 1
                            prev_code[i] = k
                P, B = N, b
            else:
                P, B = pos(), None
            x = s64()
            k = rolls(R, x)
            c["rolls" if live else "rolls_duel"] += max(k, 0)
            R = x
        st = s
    Z = stam()
    c["own_st"], c["riv_st"] = sum(b - a for a, b in zip(S[:11], Z[:11])), sum(b - a for a, b in zip(S[11:], Z[11:]))
    c["clock"] = rd32(g["clk"]) - clk
    return dict(state=os.path.basename(state), seed=seed, n=n, c=c, codes=codes, tl=tl[:60])


def env(build):
    e = {k: v for k, v in os.environ.items() if not k.startswith(("IE_", "EMU3DS", "BENCH"))}
    e["IE_SAVEDIR"] = os.environ.get("IE_SAVEDIR", "save")
    if build == "120":
        e.update(IE_HZ120="1", IE_INTERP120="1", EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT="2", BENCH_CPU="100")
    for k, v in os.environ.items():                 # X_IE_...=v: extra flags for the patched builds
        if k.startswith("X_") and build != "orig":
            e[k[2:]] = v
    return e


def load(build):
    p = os.path.join(OUT, build + ".jsonl")
    return [json.loads(x) for x in open(p)] if os.path.exists(p) else []


def run(a):
    states, seeds, n, builds = a[0].split(","), int(a[1]), int(a[2]), a[3].split(",")
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 3
    os.makedirs(OUT, exist_ok=True)
    todo = []
    for b in builds:
        if b != "orig":
            subprocess.run([sys.executable, "-c", "import even120; even120.words('1')"], env=env(b), cwd=HERE, check=True)
        have = {(r["state"], r["seed"], r["n"]) for r in load(b)}
        for s in range(seeds):
            for st in states:
                name = st + ("_rf" if b == "120" else "") + ".st"
                if (name, s, n) not in have:
                    d = next(d for d in (os.path.join(HERE, "..", "states"), os.path.join(OUT, "st")) if any(
                        os.path.exists(os.path.join(d, name + x)) for x in ("", ".xz")))
                    todo.append((s, b, os.path.join(d, name)))
    todo.sort()

    def one(j):
        s, b, st = j
        r = subprocess.run([sys.executable, __file__, "--child", st, str(s), str(n), b], env=env(b), capture_output=True, text=True)
        x = [z for z in r.stdout.splitlines() if z.startswith("{")]
        if x:
            with open(os.path.join(OUT, b + ".jsonl"), "a") as fh:
                fh.write(x[-1] + "\n")
        else:
            print("failed", b, os.path.basename(st), s, (r.stderr or r.stdout)[-200:])
    with ThreadPoolExecutor(jobs) as ex:
        list(ex.map(one, todo))
    print("done", len(todo))


def report(a):
    b0, b1 = (a + ["orig", "60"])[:2] if len(a) >= 2 and not a[0].startswith("--") else ("orig", "60")
    pick = a[a.index("--states") + 1].split(",") if "--states" in a else None
    key = lambda r: (r["state"].replace("_rf", "").replace(".st", ""), r["seed"], r["n"])  # noqa: E731
    X, Y = {key(r): r for r in load(b0)}, {key(r): r for r in load(b1)}
    K = [k for k in X if k in Y and (not pick or k[0] in pick)]
    print(f"{len(K)} matches of {b0} and {b1}")
    sec = lambda r: max(r["c"]["live"], 1) / 60  # noqa: E731
    rows = {"live play, s": lambda r: r["c"]["live"] / 60, "duel, s": lambda r: r["c"]["duel"] / 60,
            "own players, px/s": lambda r: r["c"]["own"] / 11 / sec(r), "rivals, px/s": lambda r: r["c"]["riv"] / 11 / sec(r),
            "own top, px per 1/30 s": lambda r: r["c"]["own_fast"], "rivals top": lambda r: r["c"]["riv_fast"],
            "own running, %": lambda r: r["c"]["own_run"] / 11 / 30 / sec(r) * 100,
            "rivals running, %": lambda r: r["c"]["riv_run"] / 11 / 30 / sec(r) * 100,
            "ball, px/s": lambda r: r["c"]["bdist"] / sec(r), "ball top": lambda r: r["c"]["bfast"],
            "ball in the air, %": lambda r: r["c"]["bfly"] / 30 / sec(r) * 100, "highest ball": lambda r: r["c"]["hmax"],
            "own ball, %": lambda r: r["c"]["poss0"] / 30 / sec(r) * 100, "rival ball, %": lambda r: r["c"]["poss1"] / 30 / sec(r) * 100,
            "new owner per 10 s": lambda r: r["c"]["changes"] / sec(r) * 10,
            "change of team per 10 s": lambda r: r["c"]["steals"] / sec(r) * 10,
            "duels per 10 s": lambda r: r["c"]["duels"] / sec(r) * 10, "3D scenes": lambda r: r["c"]["shots3d"],
            "goals": lambda r: r["c"]["goals"], "random rolls per s": lambda r: r["c"]["rolls"] / sec(r),
            "rolls outside play": lambda r: r["c"]["rolls_duel"], "stamina own": lambda r: r["c"]["own_st"],
            "stamina rivals": lambda r: r["c"]["riv_st"], "clock per live s": lambda r: r["c"]["clock"] / sec(r)}
    print(f"{'':26}{b0:>10}{b1:>10}{'change':>9}{'±95%':>8}   paired difference")
    for n, fn in rows.items():
        u, v = [fn(X[k]) for k in K], [fn(Y[k]) for k in K]
        d = [q - p for p, q in zip(u, v)]
        mu, mv, md = (sum(z) / len(z) for z in (u, v, d))
        sd = (sum((z - md) ** 2 for z in d) / max(len(d) - 1, 1)) ** .5
        ci = 1.96 * sd / len(d) ** .5
        base = abs(mu) or 1
        print(f"{n:26}{mu:10.2f}{mv:10.2f}{(mv - mu) / base * 100:8.1f}%{ci / base * 100:7.1f}%{'  <-- beyond noise' if abs(md) > ci and ci else ''}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--child":
        print(json.dumps(match(a[1], int(a[2]), int(a[3]), a[4])))
    else:
        {"run": run, "report": report}[a[0]](a[1:])
