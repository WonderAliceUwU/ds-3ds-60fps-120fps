"""Every movie of the game, original and patch: put its name in the place of the one that opens the first episode.
    movies.py run FIRST LAST MODE | movies.py all | movies.py report
Per movie: time of its own clock (0x4A44B0, units of 1/2000000 s) after each 10 steps."""
import os
import pickle
import subprocess
import sys

sys.path.insert(0, "games3ds/aa4/notes")
T0, T1 = 0x2E271C, 0x2E2810
OUT = "out/aa4/movies"


def run(a, b, mode):
    from aa4 import AA4
    code = open("out/aa4/code.bin", "rb").read()
    w = lambda x: int.from_bytes(code[x - 0x100000:x - 0xFFFFC], "little")
    tab = [x for x in range(T0 - 0x60, T1, 4) if 0x2BA200 <= w(x) < 0x2BAA00]
    names = sorted({w(x) for x in tab})
    g = AA4(f"mvs{a}{mode}", fps=60 if mode == "orig" else 120)
    for k in range(a, min(b, len(names))):
        g.load("out/aa4/episel.st", patch=mode != "orig")
        for x in tab:
            g.write(x, names[k])
        g.jump(0, 0x80)
        nm = code[names[k] - 0x100000:][:60].split(b"\0")[0].decode()
        log, start = [], None
        for i in range(1200):
            g.step()
            if g.read(0x3DE8FD, "u8") == 1 and g.read(0x3DEA45, "u8") == 0:
                g.started()
            t = g.read(0x4A44B0)
            if start is None and g.read(0x4A438C) and i > 60:
                start = i
            if start is not None:
                log.append((g.read(0x4A438C), t, g.read(0x3DE8F4)))
                if len(log) >= 400:
                    break
        pickle.dump((nm, start, log), open(f"{OUT}/{k:02d}_{mode}.pkl", "wb"))
    os._exit(0)


def report():
    ok = 0
    n = len([f for f in os.listdir(OUT) if f.endswith("orig.pkl")])
    for k in range(n):
        o, p = (pickle.load(open(f"{OUT}/{k:02d}_{m}.pkl", "rb")) for m in ("orig", "patch"))
        if not o[2] or not p[2]:
            print(o[0], "did not start", len(o[2]), len(p[2]))
            continue
        d = lambda L: L[2][-1][1] - L[2][0][1]
        s = lambda L: L[2][-1][0] - L[2][0][0]
        good = abs(s(o) - s(p)) <= 3
        ok += good
        if not good or k < 3:
            print(o[0], "clock original", s(o), d(o), "patch", s(p), d(p), "starts", o[1], p[1])
    print(f"movies {n}, same pace {ok}")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    if sys.argv[1] == "all":
        jobs = [(a, m) for a in range(0, 60, 15) for m in ("orig", "patch")]
        for i in range(0, len(jobs), 2):
            [p.wait() for p in [subprocess.Popen([sys.executable, __file__, "run", str(a), str(a + 15), m], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for a, m in jobs[i:i + 2]]]
    report()
