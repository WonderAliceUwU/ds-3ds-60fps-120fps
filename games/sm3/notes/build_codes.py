"""Build the Spider-Man 3 codes from the cave sources (caves/*.s) and the patch list below.

    .venv/bin/python games/sm3/notes/build_codes.py 2      # 60 fps -> games/sm3/codes.txt
    .venv/bin/python games/sm3/notes/build_codes.py 4      # 120 fps (WideMelon 120) -> games/sm3120/codes.txt
    .venv/bin/python games/sm3/notes/build_codes.py 2 --check   # compare with the codes.txt there, write nothing

F = game steps per original step (the original runs 30 fixed steps a second, 2 VBlanks each). The caves
get F and SH = log2(F) as assembler symbols; the direct patches below are functions of F. Nothing here
is a precomputed value: write the original one and how it scales (speed / F, acceleration / F^2, step
count x F).
"""
import difflib
import math
import os
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games", "sm3", "caves")


def cave(base, name):
    return ("cave", base, name)


def asm(addr, template, note=None, value=None):
    """One patched instruction. "{}" in the template is value(F)."""
    return ("asm", addr, template, note, value)


def word(addr, value, note=None):
    """One patched data word: value(F)."""
    return ("word", addr, value, note)


def accel(v):       # added to a speed once per step
    return lambda F: v // (F * F)


def steps(n):       # a number of steps
    return lambda F: n * F


SECTIONS = [
    ("""60 fps: limiter interval = 1 VBlank. The game scales its physics by this interval itself
(getter 0x02048BA8, 142 callers: substep loops, divisions), so nothing else needs rescaling.""", [
        word(0x02134C70, lambda F: 1),
    ]),
    ("""Jump hold boost (variable jump height): while X is held, vy -= [obj+0x324]*interval each step, while
counter < limit = c0 + [obj+0x320]/interval (set at takeoff, 0x0206FB74). At 30 the first boost lands
2 substeps after takeoff; at 60 it would land 1 substep after, so every jump got half a boost extra
(+15-30 % height). Cave at 0x023DFE00: also require counter >= c0 + 2 (14 boosts of 48 = 7 of 96).""", [
        cave(0x023DFE00, "jump.s"),
        asm(0x0206E36C, "bl 0x023DFE00"),
    ]),
    ("""Combat and touch at the original 30 Hz (cave source: caves/gate30.s). The touch gesture manager
(0x02045708: stroke tracker 0x0204900C with per-sample speed threshold, 3-sample grace, smoothing,
hold counter) runs per game step, so at 60 short swipes passed and slow ones failed. The
character push-apart 0x02087F98 (ends the punch lunge and starts the knockback) is checked per step,
so at 60 the lunge stopped one substep earlier (+382 instead of +666). Gameplay only (limiter
enable set): touch sample on even steps, gesture manager on odd steps, player push-apart on even
steps, other characters' push-apart on odd steps.""", [
        cave(0x023DFE1C, "gate30.s"),
        asm(0x02087FA0, "bl 0x023DFE1C"),
        asm(0x02045708, "b 0x023DFE7C"),
        asm(0x020488A4, "bl 0x023DFEA4"),
    ]),
    ("""Dodge (player state 480): its move object (vtable 0x0211C630, mover 0x02094134) gets accel
[0x020CC668](800)*interval, applied once per step: it needs interval^2 (1600 at 30 = 400 at 60), so at
60 the dodge arc ended early. Readers of 0x020CC668: 0x0207FDA4, 0x02080754 only.""", [
        word(0x020CC668, accel(1600)),
        """Dodge wind-up: the move object is created after counter [player+0x2DC] reaches 3 steps
(0x02076F50 cmp r0,#3); 6 steps at 60.""",
        asm(0x02076F50, "cmp r0, #{}", value=steps(3)),
    ]),
    ("""Animations at the original speed (cave source: caves/anim.s, 0x023DFB00-0x023DFB27). The per-step
animation update 0x0205BA94 advances every animated object by 4 quarter frames (1 frame) per step with
no interval scaling, so at 60 all animations, and every state that ends on an animation event (web-pull
wind-up 479, ...), ran at 2x. With the 60 fps code on (interval 1, limiter enabled) advance 2 per step.""", [
        cave(0x023DFB00, "anim.s"),
        asm(0x0205BA98, "b 0x023DFB00", "jump from the update wrapper (was mov r1,#4)"),
    ]),
    ("""Mission threat meter at the original speed (cave source: caves/threat.s, 0x023DFB30-0x023DFB6B).
Threat sources (update 0x020981D0) add 5 to the meter every 31 steps with a per-step countdown that
ignores the interval, so at 60 the meter filled twice as fast (first mission failed at ~45 s).
With the 60 fps code on, the countdown and its tick only run on even steps (62 steps per tick).""", [
        cave(0x023DFB30, "threat.s"),
        asm(0x0209822C, "bl 0x023DFB30", "before the countdown in 0x020981D0 (was cmp r0,#0)"),
    ]),
    ("""Game clock at 30 Hz (cave source: caves/clock.s, 0x023DFB70-0x023DFBAB).
0x02137224 is a step clock used as "now" for timestamp windows by 70+ functions (e.g. the wall
double-tap Up jump, window 7 steps). It advanced every step, so at 60 those windows were half as
long. With the 60 fps code on it only advances on even steps.""", [
        cave(0x023DFB70, "clock.s"),
        asm(0x0204D54C, "bl 0x023DFB70", "clock increment in the world update 0x0204D52C (was add r2,r2,#1)"),
    ]),
    ("""Mover at 60 (cave source: caves/mover.s, 0x023DFC00-0x023DFD33, codes from notes/build_mover.py).
Launched, juggled, pulled and retrieved characters move with a second integrator (obj+0xB4, update
0x02089748) that runs once per step with a time factor f = [m+0x3C] and no interval scaling, so at 60
the whole arc (rise, apex slow motion, fall, bounce, slide) played at 2x. Only with the 60 fps code on
(interval 1 and limiter enabled; cutscenes untouched): f is halved in the ramp and position step, so
gravity and per-step requests give the same v(t) and x(t); one-shot impulses (launch, hit/pull,
landing bounce) are doubled to keep their velocity change; the two continuous requests (ground
friction, edge damping) are halved back; the apex hang countdown and its f -= 10 ramp (0x02022EB4)
run on even steps; the floor query box of movers reaches 0x28 lower, because a grounded mover sinks
only 19 per step at 60 and the floor was found every other step (half friction); the player's attack
hit check (0x0207C50C) runs on even steps, because at 60 it saw the lunge after one substep and the
launch hit one 30-fps step early (thug launched before its second push-apart).""", [
        cave(0x023DFC00, "mover.s"),
        asm(0x02089770, "bl 0x023DFC00", "A: double the requests (was mov r7,r0)"),
        asm(0x020897E4, "bl 0x023DFC30", "F: f/2 in the x ramp (was ldr r1,[r5,#0x3c])"),
        asm(0x020897F0, "bl 0x023DFC30", "F: f/2 in the x position step"),
        asm(0x0208980C, "bl 0x023DFC30", "F: f/2 in the y ramp"),
        asm(0x02089818, "bl 0x023DFC30", "F: f/2 in the y position step"),
        asm(0x0208A328, "bl 0x023DFC58", "H: half ground friction request (was bl 0x02089850)"),
        asm(0x0208A428, "bl 0x023DFC58", "H: half edge damping request (was bl 0x02089850)"),
        asm(0x0202300C, "bl 0x023DFC80", "T: apex hang countdown on even steps (was sub r0,r0,#1)"),
        asm(0x0207C518, "bl 0x023DFCC0", "P: player attack hit check on even steps (was bl 0x02070A38)"),
        asm(0x0208981C, "bl 0x023DFD40", "Y: gravity term in the y position step (was ldr r0,[r5,#0x24])"),
        asm(0x0208AF78, "bl 0x023DFD00", "S: floor query box +0x28 down for movers (was str ip,[sp,#0x10])"),
    ]),
]

HEADER = """\
# Action Replay codes for this game: "ADDRESS VALUE" in hex, one per line.
# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>
# Group with "## Title" and comment each code with its reason.
"""


def lines_of(item, F):
    if item[0] == "cave":
        _, base, name = item
        src = f".equ F, {F}\n.equ SH, {int(math.log2(F))}\n" + open(os.path.join(CAVES, name)).read()
        # zero words are padding (.org): the cave area is zero already
        return [f"{a:08X} {v:08X}" for a, v in assemble(base, src) if v]
    if item[0] == "word":
        _, addr, value, note = item
        out = [f"{addr:08X} {value(F) & 0xFFFFFFFF:08X}"]
    else:
        _, addr, template, note, value = item
        (_, w), = assemble(addr, template.format(value(F)) if value else template)
        out = [f"{addr:08X} {w:08X}"]
    return ([f"# {note}"] if note else []) + out


def render(F):
    out = [HEADER]
    for title, items in SECTIONS:
        out += ["## " + t for t in title.strip().split("\n")]
        for it in items:
            if isinstance(it, str):
                out += ["## " + t for t in it.strip().split("\n")]
            else:
                out += lines_of(it, F)
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def code_lines(text):
    return [c.upper() for c in (raw.split("#", 1)[0].strip() for raw in text.splitlines()) if c]


def main():
    F = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if F not in (2, 4):
        raise SystemExit("factor must be 2 or 4")
    out = os.path.join(ROOT, "games", "sm3" if F == 2 else "sm3120", "codes.txt")
    text = render(F)
    n = len(code_lines(text))
    if "--check" in sys.argv:
        old = open(out).read()
        same = code_lines(old) == code_lines(text)
        print(f"factor {F}: {n} codes, {'IDENTICAL to' if same else 'DIFFERENT from'} {os.path.relpath(out, ROOT)}"
              + (" (comments too)" if old == text else ""))
        if not same:
            print("\n".join(difflib.unified_diff(code_lines(old), code_lines(text), "current", "built", lineterm="", n=0)))
            raise SystemExit(1)
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(text)
    print(f"factor {F}: {n} codes -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
