"""Real-60 prototype (logic every VBlank) on the bench: patch60 v0 (frame interval 1) + a rescale of
Mario's constant table (data, 0x3EFAB8..0x3EFF40) so per-VBlank physics match the original per-second.
  velocity-like x0.5, acceleration-like (per step^2) x0.25, frame counts x2.
Usage: real60.py <state> <orig|real|real_st> "<steps>"   -> per VBlank Mario X/Y/vx/vy, step counter."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(__file__))
import sm, patch60

P, V = 0x17066458, 0x1706647C   # Mario pos / velocity in 1-1 (w11)
VEL = [0x3EFB18, 0x3EFB50, 0x3EFB54, 0x3EFB58, 0x3EFB74, 0x3EFBDC, 0x3EFC4C, 0x3EFEB4,
       0x3EFB1C, 0x3EFB34, 0x3EFB38,   # + run speed 22 (Y) and two more 22s read while running
       0x3EFC40, 0x3EFC54,   # wall slide: fall cap 32 (0x1751E4), side speed cap 10 (0x174D80)
       0x3EFC44,   # wall jump horizontal speed 15
       0x3EFC90, 0x3EFC78,   # long jump 0x196480: forward 27 (set), min air speed 5 (0x1733D4)
       0x3EFC9C,   # slow long jump (from a walk or a roll, same 0x196480, other param object): forward 21
       0x3EFC0C,   # crawl speed 7 (0x2533A4)
       0x3EFDA8, 0x3EFCA8,   # turn skid entry 0x2D3D60: per-step displacement >= 15 (getter +0x2C8); side somersault forward speed 9
       0x3EFBEC]   # slide -> crawl: per-step displacement below 7 (squared into a transition condition at level load, 0x1BAC1C via 0x1AF3A4; predicate 0x1BABC8)
# Vertical launches ADDED to the grounded vy (orig -3.8 per step = gravity 0x3EFAF4, which the patch
# scales as an acceleration, 1/K^2, not 1/K as a velocity). launch() compensates that and the
# discretization so the apex matches the original. addr -> G (the move's gravity per step).
# Crouch launches 0x19D980: 37 (getter +0x138), 55 backflip (+0x13C), G 3.8; long jump 0x196480: up 26, G 2.
LAUNCH = {0x3EFC1C: 3.8, 0x3EFC20: 3.8, 0x3EFC8C: 2.0,
          0x3EFC98: 3.0,   # slow long jump: up 31, G 3
          0x3EFCA4: 3.2}   # side somersault: up 51, G 3.2
GROUND_G = 3.8   # 0x3EFAF4: the grounded vy is -GROUND_G per step (orig), -GROUND_G/K^2 in the patch


def launch(v, g, K=2):
    """Launch value for an added vertical launch v (orig per-step units) with gravity g per step:
    first per-VBlank rise u = U/K + g(K-1)/(2K^2) with U = v - GROUND_G (orig first rise), so the
    apex matches (semi-implicit Euler apex ~ u^2/2g' + u/2); the launch adds to -GROUND_G/K^2.
    K=2: v/2 - 0.95 + g/8."""
    return (v - GROUND_G) / K + g * (K - 1) / (2 * K * K) + GROUND_G / (K * K)
ACC = [0x3EFAF4, 0x3EFBC0, 0x3EFBD0, 0x3EFBE0, 0x3EFC18, 0x3EFC48, 0x3EFECC, 0x3EFED0,
       0x3EFC3C,   # wall slide gravity 2.4 (0x175190)
       0x3EFC88, 0x3EFC7C, 0x3EFC80,   # long jump: gravity 2 ([r4+8] getter +4), forward accel 2, side steer 0.5 (0x1733D4)
       0x3EFC94,   # slow long jump gravity 3 (read every air step, lr 0x19668C)
       0x3EFCA0]   # side somersault gravity 3.2
FRM = []   # 0x3EFF38 (getter +0x78) is NOT the jump hold (that is patch60 JHOLD); env FRM adds entries


# Integer divisors (x4): air control 0x18E3A8: ramp f += (1-f)*t/[0x3EFB64]=30 with t counting
# VBlanks now; accel = 14*f/[0x3EFB60]=4 (and the 0.35 drag term) in per-VBlank velocity units.
INTMUL = [(0x3EFB30, 2),   # run ramp: v += 22/60 per step (0x1A42E8)
          (0x3EFB28, 2),   # over-speed decay to walk: v -= 14/60 per step (0x1A4350 -> 0x252864), e.g. after a slow long jump
          (0x3EFB40, 2), (0x3EFB44, 2),   # run counter [r4+0x34] up to 15, ratio count/3 (0x1A3AC0)
          (0x3EFB24, 2),   # run frame threshold 5 (0x1A4028)
          (0x3EFC14, 2),   # crouch charge 10 steps (0x253170): longer = backflip, shorter = crouch jump
          (0x3EFDD0, 2),   # 0x175918: counter [+0x20] +1 per update up to 7 (flag [+0x24] while below)
          (0x3EFDA0, 2),   # turn skid brake 0x1812FC: v = v0*(1-(t/[0x3EFDA0]=4)^2), t +1 per update (getter +0x2C0)
          (0x3EFDA4, 2)]   # turn skid entry 0x2D3D60: latch [+0x10] = 15 evaluations after a reversal (getter +0x2C4)
# per-step multipliers -> sqrt: 0.88 = short-hop cut (0x18E29C), 0.8 = crawl direction blend (0x253300)
SQRT = [0x3EFB68, 0x3EFC10,
        0x3EFBFC, 0x3EFC04]   # crouch slide from a run 0x181AEC: two 0.93 frictions (velocity object 0x2D3218 / 0x2D3224)


def apply_table(emu, vel=VEL, acc=ACC, frm=None):
    if frm is None:
        extra = os.environ.get("FRM")
        frm = FRM + ([int(x, 16) for x in extra.split(",")] if extra else [])
    for a, g in LAUNCH.items():
        emu.write(a, struct.unpack("<I", struct.pack("<f", launch(emu.read(a, "f32"), g)))[0], 4)
    for a in vel:
        emu.write(a, struct.unpack("<I", struct.pack("<f", emu.read(a, "f32") * 0.5))[0], 4)
    for a in acc:
        emu.write(a, struct.unpack("<I", struct.pack("<f", emu.read(a, "f32") * 0.25))[0], 4)
    for a in frm:
        emu.write(a, emu.read(a) * 2, 4)
    for a in SQRT + [int(x, 16) for x in os.environ.get("SQRT", "").split(",") if x]:
        emu.write(a, struct.unpack("<I", struct.pack("<f", emu.read(a, "f32") ** 0.5))[0], 4)
    for a, k in INTMUL + [(int(x.split("*")[0], 16), int(x.split("*")[1]))
                          for x in os.environ.get("MUL", "").split(",") if x]:
        emu.write(a, emu.read(a) * k, 4)


def make(st, mode):
    path = os.path.join(sm.STATES, st + ".st")
    if mode == "orig":
        return sm.make_emu(path)
    emu = sm.make_patched(patch60.build(os.environ.get("VAR", "real")), path)
    if mode == "real_st":            # state already made in "real" (table scaled before level load)
        return emu
    apply_table(emu)
    return emu


if __name__ == "__main__":
    st, mode, script = sys.argv[1], sys.argv[2], sys.argv[3]
    emu = make(st, mode)
    pre = os.environ.get("PRE")      # e.g. from w1map: enter 1-1 first (logic at 60 in "real")
    if pre:
        for step in pre.split():
            k, f = step.rsplit(":", 1)
            emu.run(int(f), keys=None if k == "w" else k)
        if os.environ.get("SAVE"):
            emu.save_state(os.path.join(sm.STATES, os.environ["SAVE"] + ".st"))
    n = 0
    for step in script.split():
        k, f = step.rsplit(":", 1)
        if k.startswith("S="):
            emu.stick = tuple(map(float, k[2:].split(","))); k = "w"
        for _ in range(int(f)):
            emu.step(None if k == "w" else k)
            n += 1
            print("%4d %10.3f %10.3f %8.3f %8.3f" % (n, emu.read(P, "f32"), emu.read(P + 4, "f32"),
                                                   emu.read(V, "f32"), emu.read(V + 4, "f32")))
        emu.stick = None
