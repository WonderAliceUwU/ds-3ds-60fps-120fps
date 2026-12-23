"""Matches with the stylus used as a player does: lines drawn from the player with the ball (long, curved, one replacing
another), lines and taps for the others, commands in duels. The plan is made while the ORIGINAL plays, with what it sees,
and saved as one touch per 1/60 s; exact30.py then plays the same touches on the original and on a build.

    EMU3DS_CORE=rf EMU3DS_VBLANK_MULT=1 BENCH_CPU=100 carry.py <rf state> <VBlanks at 60> <seed> <out.json> [--game 2] [--shoot]

--shoot: whoever has the ball runs for the other goalkeeper and shoots (a tap at the goal), and the first moment of every kind
of duel is printed (match process state 11 = between players, 13 = a shot in the way, 15 = goalkeeper).

Bottom screen = (world - camera) * 1.25. Ends with how much was covered (time with the ball, lines drawn from its carrier).
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
CAM = {"1": 0x8609BA8, "2": 0x85664BC}


def main():
    a = sys.argv[1:]
    game = a[a.index("--game") + 1] if "--game" in a else "1"
    os.environ.setdefault("IE_SAVEDIR", "save" if game == "1" else "save_ie2_1212")
    import fidelity
    from ie import make_emu, nodraw, settle
    g, n, r = fidelity.A[game], int(a[1]), random.Random(int(a[2]))
    e = make_emu(a[0])
    settle(e)
    nodraw(e)
    s32 = lambda x: e.read(x, "s32")  # noqa: E731
    tab = e.read(g["mgr"] + g["tab"])
    ps = [e.read(tab + 8 + 4 * i) for i in range(22)]
    pp = lambda p: p + g["pos"] if g["pos"] else e.read(p + 0xE8)  # noqa: E731
    cam = CAM[game]
    ball = lambda: g["ball"] or e.read(g["mgr"] + 0xB7C)  # noqa: E731

    def scr(x, y):
        return (x / 4096 - s32(cam)) * 1.25, (y / 4096 - s32(cam + 4)) * 1.25

    ours = [i for i in range(11) if ps[i]]
    shoot = "--shoot" in a
    out, plan, nxt, c = [], [], 8, dict(own=0, lines=0, lines_carrier=0, taps=0, duels=0)
    last = None
    for f in range(n):
        ph = e.read(g["proc"] + 0xC, "u8") if e.host(g["proc"]) else 255
        o = s32(ball() + 0x48)
        if ph != last and ph in (11, 13, 15) and shoot:
            print(f"state {ph} at {f}", flush=True)
        c["own"] += ph == 4 and o in ours
        c["duels"] += ph == 11 and last != 11
        last = ph
        if not plan and f >= nxt:
            if ph != 4:                                         # a command, now and then
                plan = [(r.choice([50, 50, 270]), 220)] * 6
                nxt = f + 6 + r.randint(30, 70)
            else:
                who = o if o in ours else min(ours, key=lambda i: sum((s32(pp(ps[i]) + 4 * k) - s32(ball() + 4 * k)) ** 2 for k in (0, 1)))
                x, y = scr(s32(pp(ps[who])), s32(pp(ps[who]) + 4))
                if not (4 < x < 316 and 4 < y < 236) or f < 12:   # first the tap a kick-off waits for
                    q = r.choice([i for i in ours if i != who])         # at a team mate
                    q = scr(s32(pp(ps[q])), s32(pp(ps[q]) + 4))
                    plan, c["taps"] = [(int(min(310, max(10, q[0]))), int(min(200, max(10, q[1]))))] * 6, c["taps"] + 1
                elif shoot and o in ours:
                    kx, ky = scr(s32(pp(ps[11])), s32(pp(ps[11]) + 4))
                    if 5 < kx < 315 and 5 < ky < 235:           # the goal is in sight
                        plan = [(int(kx), int(max(4, ky - 12)))] * 6
                    else:
                        d = max(abs(kx - x), abs(ky - y), 1)
                        q = min(312, max(8, x + (kx - x) / d * 110)), min(205, max(12, y + (ky - y) / d * 110))
                        plan = [(int(x + (q[0] - x) * i / 12), int(y + (q[1] - y) * i / 12)) for i in range(13)]
                elif o in ours and r.random() < .1:             # a pass
                    plan, c["taps"] = [(r.randint(20, 300), r.randint(20, 200))] * 6, c["taps"] + 1
                else:                                           # a line of 1 to 4 legs from the player
                    pts = [(x, y)]
                    for _ in range(r.randint(1, 4)):
                        q = pts[-1]
                        pts.append((min(312, max(8, q[0] + r.uniform(-110, 110))), min(205, max(12, q[1] + r.uniform(-110, 60)))))
                    v = r.choice([2, 4, 7, 12])                 # stylus speed, pixels per 1/60 s
                    for p, q in zip(pts, pts[1:]):
                        m = max(2, int(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** .5 / v))
                        plan += [(int(p[0] + (q[0] - p[0]) * i / m), int(p[1] + (q[1] - p[1]) * i / m)) for i in range(m)]
                    plan += [plan[-1]] * r.choice([0, 0, 10])   # held at the end
                    c["lines"] += 1
                    c["lines_carrier"] += o in ours
                nxt = f + len(plan) + r.choice([10, 30, 60, 120])
        t = plan.pop(0) if plan else None
        out.append(t)
        e.touch = t
        e.step(None)
    json.dump(out, open(a[3], "w"))
    print(os.path.basename(a[0]), "seed", a[2], c)


if __name__ == "__main__":
    main()
