"""120 fps A/B: original (stock core, 60 VBlanks/s, state <st>) vs the K=4 build (rf core at 120
VBlanks/s, state <st120>, default w11_k4) with the same input at the same real time: each script
step of n VBlanks is n on the original and 2n at 120. Prints the floats every <every> original
VBlanks (= 2*every at 120) and the new-top-image counts.
Usage: ab120.py <st> "<steps>" <every> addr[:i]...   (env ST120=w11_k4)"""
import os, sys, subprocess, json
sys.path.insert(0, os.path.dirname(__file__))
import sm


def run(side, st, script, every, specs):
    if side == "o":
        emu, mul = sm.make_emu(os.path.join(sm.STATES, st + ".st")), 1
    else:
        import k4state
        emu, mul = k4state.make(os.path.join(sm.STATES, st + ".st")), 2
    rd = lambda: [emu.read(a, "s32") if t == "i" else round(emu.read(a, "f32"), 3) for a, t in specs]
    rows, n, new, last = [(0, rd(), 0)], 0, 0, sm.tophash(emu)
    for step in script.split():
        k, f = step.rsplit(":", 1)
        if k.startswith("S="):
            st_, _, keys_ = k[2:].partition("+")
            emu.stick = tuple(map(float, st_.split(","))); k = keys_ or "w"
        for _ in range(int(f) * mul):
            emu.step(None if k == "w" else k)
            h = sm.tophash(emu); new += h != last; last = h
            n += 1
            if n % (every * mul) == 0:
                rows.append((n // mul, rd(), new))
        emu.stick = None
    emu.screenshot(f"{sm.OUT}/shots/ab120_{side}.png")
    return rows


if __name__ == "__main__":
    if sys.argv[1] == "--side":
        print(json.dumps(run(*sys.argv[2:5], int(sys.argv[5]), json.loads(sys.argv[6])))); sys.exit()
    st, script, every = sys.argv[1], sys.argv[2], int(sys.argv[3])
    specs = [(int(a, 16), t) for a, _, t in (x.partition(":") for x in sys.argv[4:])]
    me = os.path.abspath(__file__)
    ps = [subprocess.Popen([sys.executable, me, "--side", side, s, script, str(every), json.dumps(specs)],
                           stdout=subprocess.PIPE, text=True)
          for side, s in (("o", st), ("k", os.environ.get("ST120", "w11_k4")))]
    o, r = [json.loads(p.communicate()[0]) for p in ps]
    for (n, a, na), (_, b, nb) in zip(o, r):
        print("%5d  %s  |  %s   new %d/%d" % (n, " ".join(f"{x:>9}" for x in a), " ".join(f"{x:>9}" for x in b), na, nb))
