"""Is the match logic of a build the original's, update by update? Runs a state on the original game and on the build with
the same touches at the same real time, and compares the sequence of logic states (22 players, ball, random numbers,
clock, stamina, process state), not the moments they are drawn at.

    IE_HZ120=1 IE_INTERP120=1 exact30.py <state> <n60> <seed|-> [--game 2] [--mult 2]   (state: stock-core; converted by itself)

Touches change every 1/30 s. Which VBlank of it an update reads them at differs per run: OFF is tried for the build until
the plays agree the longest.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def child(st, n, seed, patched, game, m):
    import hashlib

    import fidelity
    from ie import DRAWS, make_emu, put_words
    g = fidelity.A[game]
    w = {}
    if patched:
        import even120
        w = even120.words(game)
    from patch60 import FINE
    e = make_emu(st)
    put_words(e, {**w, **{x: 0x222 for x in DRAWS}})
    if w:
        e.write(0x42F5A0, 0, 4)
    tab = e.read(g["mgr"] + g["tab"])
    ps = [p for p in (e.read(tab + 8 + 4 * i) for i in range(22)) if p]
    if seed.endswith(".json"):                  # touches made by carry.py
        tch = [tuple(t) if t else None for t in json.load(open(seed))] + [None] * (4 * n)
    else:
        tch = fidelity.script(int(seed), 4 * n) if seed != "-" else [None] * (4 * n)
    out, last, off = [], None, int(os.environ.get("OFF", "0"))
    for f in range(n * m):
        e.touch = tch[max(0, f + off) // (2 * m) * 2]
        e.step(None)
        if w and f < 1:                         # no VBlank tick kept yet: the first fine pass would count far too much
            e.write(FINE, 0, 4)
            e.write(FINE + 8, 0, 4)
        x = [e.read_bytes(p + g["pos"], 8) if g["pos"] else e.read_bytes(e.read(p + 0xE8), 0x14) for p in ps]
        if g["pos"]:                            # the lines drawn with the stylus: points, count, where the player is on it
            x += [e.read_bytes(p + 0x118, 0x66) for p in ps]
        x += [e.read_bytes(g["ball"] or e.read(g["mgr"] + 0xB7C), 0x5C), e.read_bytes(g["rng"], 8), e.read_bytes(g["clk"], 4), e.read_bytes(g["proc"] + 0xC, 2)]
        k = [hashlib.md5(b"".join(x[:-4])).hexdigest()[:8], hashlib.md5(x[-4]).hexdigest()[:8], x[-3].hex(), x[-2].hex(), x[-1].hex()]
        if k != last:
            out.append([f / m] + k + [0])
        out[-1][-1] += 1                                    # how many VBlanks it was seen for
        last = k
    print(json.dumps(out))


def main():
    a = sys.argv[1:]
    if a[0] == "--child":
        return child(a[1], int(a[2]), a[3], a[4] == "1", a[5], int(a[6]))
    game = a[a.index("--game") + 1] if "--game" in a else "1"
    mult = a[a.index("--mult") + 1] if "--mult" in a else "2"
    from rfstate import convert
    rf = os.path.join(os.environ.get("TMPDIR", "/tmp"), f"exact_{os.getpid()}.st")
    if "--rf" in a:                         # already a state of the rf core
        rf = a[0]
    else:
        convert(a[0], rf)
    import even120
    even120.words(game)
    base = dict(os.environ, BENCH_CPU="100", EMU3DS_CORE="rf")
    base.setdefault("IE_SAVEDIR", "save" if game == "1" else "save_ie2_1212")

    def go(p, m, off):
        for _ in range(3):                  # the core sometimes dies at start when several run at once
            j = subprocess.run([sys.executable, __file__, "--child", rf, a[1], a[2], str(p), game, m], env=dict(
                base, EMU3DS_VBLANK_MULT=m, OFF=str(off)), capture_output=True, text=True)
            o = [x for x in j.stdout.splitlines() if x.startswith("[")]
            if o:
                return json.loads(o[-1])
            print("  retry", p, off, j.returncode, j.stderr[-300:])
        sys.exit("failed")

    offs = [0] if a[2] == "-" else range(int(os.environ.get("OFF0", "-1")), int(os.environ.get("OFF1", str(2 * int(mult) + 1))))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        u, *vs = ex.map(lambda j: go(*j), [(0, "1", 0)] + [(1, mult, o) for o in offs])

    def walk(v, i, j):
        """pairs of equal states, and where they part. One seen for a single VBlank may be missing in the other run (an
        update caught in the middle, or two on neighbouring VBlanks), and the first ones may differ: a run starts anywhere."""
        got = []
        while i < len(u) and j < len(v):
            if u[i][1:-1] == v[j][1:-1]:
                got.append((u[i], v[j]))
                i, j = i + 1, j + 1
            elif v[j][-1] == 1:
                j += 1
            elif u[i][-1] == 1:
                i += 1
            else:
                return got, (u[max(0, i - 3):i + 4], v[max(0, j - 3):j + 4])
        return got, None

    got, end = max((walk(v, i, j) for v in vs for i in range(4) for j in range(4)), key=lambda r: len(r[0]))
    print(f"{os.path.basename(a[0])} seed {a[2]}: {len(got)} equal logic states, "
          + (f"to second {got[-1][0][0] / 60:.1f} (build {got[-1][1][0] / 60:.1f})" if got else "none")
          + (", all" if not end else ", THEN DIFFERENT:"))
    for t, w in zip(("original", "build"), end or ()):
        print(f"  {t:8}", *(f"{r[0]:.1f}:" + "/".join(q[:8] for q in r[1:-1]) for r in w), sep="  ")
    by, drift = {}, []
    for x, y in got:
        by[x[5]] = by.get(x[5], 0) + 1
        d = round((y[0] - x[0]) * 2) / 2
        if not drift or abs(drift[-1][1] - d) > 1.5:
            drift.append((round(x[0]), d))
    print("  equal states per process state/sub:", by, "\n  build later by (1/60 s): " + " ".join(f"at {t}: {d:+}" for t, d in drift[:12]))


if __name__ == "__main__":
    main()
