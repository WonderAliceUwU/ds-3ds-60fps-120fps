"""Batch of even120.py runs, 4 emulators at a time: each case at 60 Hz once and at 120 Hz per emulated CPU clock.

    IE_HZ120=1 IE_INTERP120=1 .venv/bin/python games3ds/ie123/notes/ab120.py <case,...> [--cpu 100,70] [--n 60]
        [--script "LEFT+B*60"] [--report pace|ideal|new]     (cases: CASES below; data: even_<case>_<cpu>_2.npz)

pace: straight walk, evenness of the drawn background; ideal: every object against the 60 Hz run (100 % only);
new: new pictures and pass pattern."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import even120 as E  # noqa: E402

CASES = {   # name: (state in out/ie123/hz120, game, bench save, script)
    "ie1": ("field_rf.st", "1", "modtest/save", "LEFT+B*60"),
    "ie2": ("field_m2boot.st", "2", "modtest/save_hz120", "LEFT+B*60"),
    "live1": ("zeus_play_rf.st", "1", "save", "-*4,touch:120:60*4"),     # from states/ with rfstate.py: the original game's memory
    "duel1": ("duel1_rf.st", "1", "save", "-*60"),
    "duel2": ("ie2_duel_rf.st", "2", "save_ie2_1212", "-*20,touch:50:220*6"),
    "story02": ("story02.st", "2", "modtest/save_n2", "-*10,A*3,-*30,A*3,-*60"),     # IE2 dialog outdoors (stock state)
    "story03": ("story03.st", "2", "modtest/save_n2", "-*10,A*3,-*30,A*3,-*60"),     # IE2 dialog in the caravan
    "live2": ("live2_rf2.st", "2", "save_ie2_1212", "-*4,touch:120:60*4"),
}


def job(case, m, cpu, n, script):
    st, game, save, sc = CASES[case]
    tag = f"{case}_{cpu}" if m == 2 else f"{case}_ref"
    env = dict(os.environ, EMU3DS_CORE="rf", EMU3DS_VBLANK_MULT=str(m), BENCH_CPU=str(cpu) if m == 2 else "", IE_SAVEDIR=save)
    out = os.path.join(E.DIR, f"even_{tag}_{m}.npz")
    for _ in range(3):                      # the core sometimes dies at start when several run at once
        if os.path.exists(out):
            os.remove(out)
        r = subprocess.run([sys.executable, os.path.join(HERE, "even120.py"), os.path.join(E.DIR, st), str(n), script or sc,
                            "--game", game, "--tag", tag, "--child", "--m", str(m)], env=env, capture_output=True, text=True)
        if os.path.exists(out):
            return None
    return f"{tag} mult {m} failed ({r.returncode}): {(r.stdout + r.stderr)[-600:]}"


def main():
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d  # noqa: E731
    cases, cpus, n = a[0].split(","), [int(c) for c in opt("--cpu", "100").split(",")], int(opt("--n", "60"))
    for g in {CASES[c][1] for c in cases}:
        E.words(g)
    jobs = [(c, 1, 100, n, opt("--script")) for c in cases] + [(c, 2, p, n, opt("--script")) for c in cases for p in cpus]
    with ThreadPoolExecutor(4) as ex:
        for err in ex.map(lambda j: job(*j), jobs):
            if err:
                print(err)
    for c in cases:
        for p in cpus:
            link = os.path.join(E.DIR, f"even_{c}_{p}_1.npz")
            if os.path.lexists(link):
                os.remove(link)
            os.link(os.path.join(E.DIR, f"even_{c}_ref_1.npz"), link)
            for rep in opt("--report", "pace").split(","):
                {"pace": E.pace, "ideal": E.ideal, "new": E.news, "quarters": E.quarters}[rep](f"{c}_{p}")


if __name__ == "__main__":
    main()
