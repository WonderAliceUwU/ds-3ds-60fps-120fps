"""Every word of the running game's data (match manager, players, ball, timers) that differs from the original game's at the
same match clock. Finds what a build steps too often even while the play still looks the same (exact30.py compares less).

    IE_HZ120=1 IE_INTERP120=1 memdiff.py <state> <from> <to> <seed> [--game 2] [--off 4]    (1/60 s; the clock must run)

--off: VBlanks the touches come earlier in the build (its updates run about 2 VBlanks ahead after a load).
"""
import os
import pickle
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = {"1": (0x8609000, 0x40000), "2": (0x8566000, 0x57000)}       # up to the CRO's own code


def child(st, a, b, seed, off, patched, game, m, out):
    import even120
    import fidelity
    from ie import make_emu, nodraw
    from patch60 import FINE
    g, e = fidelity.A[game], make_emu(st)
    if patched:
        for x, v in even120.words(game).items():
            if e.host(x):
                e.write(x, v, 4)
        e.write(0x42F5A0, 0, 4)
    nodraw(e)
    t, shots, last, same = fidelity.script(seed, 2 * b + 20), {}, None, 0
    for f in range(b * m):
        e.touch = t[(f + (off if patched else 0)) // (2 * m) * 2]
        e.step(None)
        if patched and f < 1:
            e.write(FINE, 0, 4)
            e.write(FINE + 8, 0, 4)
        c = e.read(g["clk"])
        same = same + 1 if c == last else 0
        if f >= a * m and same == m - 1:
            shots.setdefault(c, e.read_bytes(*DATA[game]))
        last = c
    with open(out, "wb") as fh:
        pickle.dump(shots, fh)


def main():
    a = sys.argv[1:]
    if a[0] == "--child":
        return child(a[1], int(a[2]), int(a[3]), int(a[4]), int(a[5]), a[6] == "1", a[7], int(a[8]), a[9])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d  # noqa: E731
    game, off, tmp = opt("--game", "1"), opt("--off", "4"), os.path.join(os.environ.get("TMPDIR", "/tmp"), f"memdiff_{os.getpid()}")
    from rfstate import convert
    convert(a[0], tmp + ".st")
    r = []
    for p, m in ((0, "1"), (1, "2")):
        env = dict(os.environ, BENCH_CPU="100", EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=m)
        env.setdefault("IE_SAVEDIR", "save" if game == "1" else "save_ie2_1212")
        subprocess.run([sys.executable, __file__, "--child", tmp + ".st", *a[1:4], off, str(p), game, m, tmp + ".pk"], env=env,
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with open(tmp + ".pk", "rb") as fh:
            r.append(pickle.load(fh))
    os.remove(tmp + ".st")
    os.remove(tmp + ".pk")
    u, v = r
    both = [c for c in u if c in v]
    print(f"{len(both)} moments with the same clock")
    w = {}
    for c in both:
        for i in range(0, len(u[c]), 4):
            if u[c][i:i + 4] != v[c][i:i + 4]:
                w.setdefault(DATA[game][0] + i, []).append((c, u[c][i:i + 4].hex(), v[c][i:i + 4].hex()))
    print(f"{len(w)} words differ (of {DATA[game][1] // 4})")
    for x, d in sorted(w.items())[:60]:
        print(f"  {x:08X} {len(d)}x, first at clock {d[0][0]:X}: " + " ".join(f"{p}/{q}" for _, p, q in d[:4]))


if __name__ == "__main__":
    main()
