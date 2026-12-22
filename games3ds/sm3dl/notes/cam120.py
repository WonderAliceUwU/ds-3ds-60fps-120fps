"""Camera A/B: original (stock core, state <st>) vs a real-60/120 build at the same real time.
Reads Mario's position (0x17066458) and the active LookAtCamera (vtable 0x3D9628, reached by
[[[[0x3E23C4]+0x54]+0x20]]; +0x34 = 9 floats: position, target, up) every <every> original
VBlanks. Side "k" = K=4 on the rf core at mult 2 (state ST120, default w11_k4); side "2" = K=2
(state REAL_STATE, default w11_r3). Prints camera - Mario offsets so lag shows as a difference.
Usage: cam120.py <st> "<steps>" <every> [k|2]"""
import os, sys, subprocess, json
sys.path.insert(0, os.path.dirname(__file__))
import sm

MARIO = 0x17066458


def cam(emu):
    p = emu.read(0x3E23C4, "u32")
    for off in (0x54, 0x20, 0):
        if not p:
            return None
        p = emu.read(p + off, "u32")
    if not p or emu.read(p, "u32") != 0x3D9628:
        return None
    return p


def sample(emu):
    m = [emu.read(MARIO + 4 * i, "f32") for i in range(3)]
    c = cam(emu)
    if c is None:
        return m + [None] * 6
    f = [emu.read(c + 0x34 + 4 * i, "f32") for i in range(6)]
    return [round(x, 2) for x in m + [f[i] - m[i % 3] for i in range(6)]]


def run(side, st, script, every):
    if side == "o":
        emu, mul = sm.make_emu(os.path.join(sm.STATES, st + ".st")), 1
    elif side == "k":
        import k4state
        emu, mul = k4state.make(os.path.join(sm.STATES, os.environ.get("ST120", "w11_k4") + ".st")), 2
    else:
        import build_real
        emu = sm.make_patched(build_real.words(2),
                              os.path.join(sm.STATES, os.environ.get("REAL_STATE", "w11_r3") + ".st"))
        mul = 1
    rows, n = [(0, sample(emu))], 0
    for step in script.split():
        k, f = step.rsplit(":", 1)
        if k.startswith("S="):
            st_, _, keys_ = k[2:].partition("+")
            emu.stick = tuple(map(float, st_.split(","))); k = keys_ or "w"
        for _ in range(int(f) * mul):
            emu.step(None if k == "w" else k)
            n += 1
            if n % (every * mul) == 0:
                rows.append((n // mul, sample(emu)))
        emu.stick = None
    return rows


if __name__ == "__main__":
    if sys.argv[1] == "--side":
        print(json.dumps(run(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])))); sys.exit()
    st, script, every = sys.argv[1], sys.argv[2], int(sys.argv[3])
    other = sys.argv[4] if len(sys.argv) > 4 else "k"
    me = os.path.abspath(__file__)
    ps = [subprocess.Popen([sys.executable, me, "--side", s, st, script, str(every)],
                           stdout=subprocess.PIPE, text=True) for s in ("o", other)]
    o, r = [json.loads(p.communicate()[0]) for p in ps]
    print("    n   mario xyz | campos-mario xyz | camtgt-mario xyz        (top: original, bottom: %s)" % other)
    for (n, a), (_, b) in zip(o, r):
        fmt = lambda v: " ".join("%8s" % ("-" if x is None else "%.1f" % x) for x in v)
        print("%5d o %s" % (n, fmt(a)))
        print("      %s %s" % (other, fmt(b)))
