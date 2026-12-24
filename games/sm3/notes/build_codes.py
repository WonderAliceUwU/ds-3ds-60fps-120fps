"""Build the Spider-Man 3 codes from the cave sources (caves/*.s) and the patch list below.

    .venv/bin/python games/sm3/notes/build_codes.py 2      # 60 fps -> games/sm3/codes.txt
    .venv/bin/python games/sm3/notes/build_codes.py 4      # 120 fps (WideMelon 120) -> games/sm3120/codes.txt
    .venv/bin/python games/sm3/notes/build_codes.py 2 --check   # compare with the codes.txt there, write nothing
    .venv/bin/python games/sm3/notes/build_codes.py 4 --bench   # tests by game step in DeSmuME, in out/

F = the most game steps per original step (the original runs 30 fixed steps a second, 2 VBlanks each).
The caves share one block of free memory and one rate, decided each step by caves/rate.s: n = 1 << SH
steps per original step. With F = 2 n is 1 (limiter off) or 2; with F = 4 it is also 4 while the emulator
refreshes at 120 Hz. Everything else reads SH, so nothing here is a precomputed value and patches name
the cave label they call. When the ROM is there, every patched instruction is checked against it.
"""
import difflib
import glob
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

CAVES = os.path.join(ROOT, "games", "sm3", "caves")
ROM = os.path.join(ROOT, "roms", "Spider-Man 3.nds")
BASE = 0x023DF000   # caves; free area 0x023AA700-0x023DFF00
VARS = 0x023DEFE0   # their variables (0x20 bytes), never written by the codes
END = 0x023DFF00
FILES = ["rate.s", "interval.s", "body.s", "jump.s", "anim.s", "threat.s", "clock.s", "gate30.s", "dodge.s", "stagger.s",
         "mover.s", "once.s", "pose.s", "web.s"]
# The half-way pictures of the menus (F = 4 only) are C: a block of their own.
HALF, HALF_DATA, HALF_END = 0x023D4000, 0x023D4C00, 0x023D7000
HALF_FILES = ["halfhooks.s", "half.c"]
GETTER = "bl 0x02048BA8"
DIV, UDIV = "bl 0x0200D81C", "bl 0x0200DA28"

# Durations, x / interval, by function (the two calls are "max(1, x / interval)").
STEPS = """
0201F450 0201F46C 02029490 020294AC 02029858 02029874 020298B8 020298D4 02029F68 02029FB0
0202B9A0 0202B9BC 0202BAC0 0202BADC 0202BDA0 0202BDBC 0202BF34 0202BF50 0202FEEC 0202FF08
02033120 02033168 020333E4 0203342C 0203F02C 0203F04C 0204057C 0204059C 020613B4 020613D0
020615D0 020615EC 0206C840 0206C85C 0206E5E4 0206E600 0206E944 0206E960 0206EAEC 0206EB08
0206EC50 0206EC6C 0206ED00 0206ED30 0206FB44 0206FB60 0206FF00 0206FF1C 0206FF68 0206FF84
0206FFB8 0206FFD4 02070028 02070044 0207051C 02070538 02076340 0207635C 0207E324 0207E354
02080BC8 02080BE4 0209B34C 0209B368"""
# The same, but added to the game clock 0x02137224 or compared with it (enemy attack waits, cooldowns,
# hit stun, the double-tap window 0x02045F00) the sprite clock
# (0x0209B41C) or the mission time (stat 0x18, limits and best times 0x020834B0), and at 0x0206F138 a number of animation frames.
CLOCK = """
02045F28 02045F44 0201DE1C 0201DE38 0201DE6C 0201DE8C 02026A98 02026AB4 02026AE8 02026B08 02027CAC 02027CC8
02027D00 02027D1C 020281BC 020281D8 0202829C 020282B8 02028350 0202836C 02029408 02029424
0202B310 0202B32C 0202F14C 0202F168 02032CD4 02032CF0 0204B5A4 0204B5C0 020520D0 020520EC
0206E8B0 0206E8CC 0206F27C 0206F2AC 0209B41C 0209B438
0204D744 0204D760 02083518 02083534 02083574 02083598 020523C4 020523E0 02061674 02061690"""
CLOCK_U = "02019F78 02019F94 02019FC4 02019FFC"     # random wait 0x02019F58


def sites(text, new, was, note=None):
    out = [(int(a, 16), new, was, None) for a in text.split()]
    out[0] = out[0][:3] + (note,)
    return out


# (title, [(address, new instruction or data word, original instruction, note)]). {name} = cave label.
SECTIONS = [
    ("""60 fps: limiter interval = 1 VBlank, and the rate of each step (cave source: caves/rate.s).""", [
        (0x02134C70, 1, None, "limiter interval in VBlanks (2 in the original)"),
        (0x02048AA0, "bl {rate_update}", "ldrb r0, [r1, #0x10]", "end of the VBlank sync"),
    ]),
    ("""Durations and speeds (cave source: caves/interval.s). The game scales itself by the interval
(getter 0x02048BA8, 142 calls), which cannot say half a tick: each use goes through a helper.""",
     sites(STEPS, "bl {div_steps}", DIV, "durations in steps")
     + sites(CLOCK, "bl {div_clock}", DIV, "durations on the 30 Hz game clock: enemy waits and cooldowns, hit stun")
     + sites(CLOCK_U, "bl {div_clock}", UDIV, "random waits on the game clock (0x02019F58)") + [
        (0x0201C560, "bl {frames_step}", GETTER, "last animation frames of a move"),
        (0x02025B54, "bl {frames_step}", GETTER, None),
        (0x0203E080, "bl {ticks_whole}", GETTER, "path follower"),
        (0x0206E3A8, "bl {boost_amount}", "mul r2, r1, r2", "jump boost per step"),
        (0x0206E3B8, "bl {boost_release}", "mov r0, r7", None),
        (0x0201A580, "bl {speed_r1_r2_r3}", "mul r1, r2, r3", "script variables read as ticks"),
        (0x0201A5C0, "bl {speed_r1_r2_r3}", "mul r1, r2, r3", None),
     ]),
    ("""Movement (cave source: caves/body.s): the physics body moves half a tick per step at 120.""", [
        (0x020933F8, "b {body_step}", "push {r3, r4, r5, r6, r7, r8, sb, lr}", None),
    ]),
    ("""Camera (cave source: caves/interval.s): smoothing, look speed and acceleration.""", [
        (0x0203FA50, "bl {smooth_r5}", GETTER, "smoothing loops, by the register of their factor"),
        (0x020409F0, "bl {smooth_r5}", GETTER, None),
        (0x0203FDD4, "bl {smooth_r6}", GETTER, None),
        (0x020407B4, "bl {smooth_r6}", GETTER, None),
        (0x020417D8, "bl {smooth_r6}", GETTER, None),
        (0x0204186C, "bl {smooth_r6}", GETTER, None),
        (0x020418F4, "bl {smooth_r6}", GETTER, None),
        (0x0204260C, "bl {smooth_r6}", GETTER, None),
        (0x0204267C, "bl {smooth_r6}", GETTER, None),
        (0x0204001C, "bl {smooth_r4}", GETTER, None),
        (0x020400E4, "bl {smooth_r4}", GETTER, None),
        (0x02040758, "bl {smooth_r8}", GETTER, None),
        (0x0203F994, "bl {zoom_ramp}", "sub r1, r1, r0", "zoom ramp"),
        (0x0203F6A4, "bl {speed_r0_r1_r0}", "mul r0, r1, r0", "look speed"),
        (0x0203F6E0, "bl {accel_r1_r3_r0}", "mul r1, r3, r0", "look acceleration"),
    ]),
    ("""Jump height (cave source: caves/jump.s): the hold boost starts one original step after takeoff.""", [
        (0x0206E36C, "bl {boost_window}", "ldr r1, [r7, #0x2c4]", None),
    ]),
    ("""Combat and touch at the original 30 Hz (cave source: caves/gate30.s): gestures are judged per
sample and the character push-apart per step.""", [
        (0x02087FA0, "bl {push_gate}", "ldrb r0, [r4, #0x21]", "push-apart"),
        (0x02087FEC, "bl {push_start}", "bl 0x02087E00", "push-apart: first step"),
        (0x02088020, "bl {push_start}", "bl 0x02087E00", None),
        (0x02045708, "b {gest_gate}", "push {r3, r4, lr}", "gesture manager"),
        (0x020488A4, "bl {input_gate}", "bl 0x020486EC", "touch sample"),
    ]),
    ("""Thrown objects and projectiles burst where they do in the original (cave source: caves/gate30.s).""", [
        (0x02051A34, "b {throw_gate}", "push {r3, r4, r5, lr}", "contact check"),
    ]),
    ("""Dodge (cave sources: caves/dodge.s, caves/interval.s): wind-up and acceleration.""", [
        (0x02076F50, "bl {dodge_windup}", "cmp r0, #3", "wind-up steps"),
        (0x0207FDAC, "bl {accel_r1_r2_r3}", "mul r1, r2, r3", "acceleration of the move object"),
        (0x0208075C, "bl {accel_r1_r2_r3}", "mul r1, r2, r3", None),
        (0x0208088C, "bl {accel_r1_r2_r3}", "mul r1, r2, r3", None),
        (0x02080AA4, "bl {accel_r1_r2_r3}", "mul r1, r2, r3", None),
        (0x02080DA8, "bl {accel_r1_r2_r3}", "mul r1, r2, r3", None),
    ]),
    ("""Push of a hit on the ground (cave source: caves/stagger.s): the fall starts one original step after it.""", [
        (0x020701FC, "bl {stagger_start}", "mov r0, r6", None),
        (0x0206EF2C, "bl {stagger_air}", "cmp r0, #0", None),
    ]),
    ("""Animations at the original speed (cave source: caves/anim.s).""", [
        (0x0205BA98, "b {anim_step}", "mov r1, #4", None),
    ]),
    ("""Smooth poses of the hero, the enemies and the bosses (cave source: caves/pose.s): their animations hold
30 poses a second, the steps between two of them blend both.""", [
        (0x0205B4AC, "bl {pose_blend}", "bl 0x020584E0", None),
    ]),
    ("""Web lines and held things follow the hand every step (cave source: caves/web.s).""", [
        (0x0207B044, "bl {web_point}", "bl 0x01FFC37C", "lines of an attack: other hand, near and far end"),
        (0x0207B09C, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B110, "bl {web_start}", "cmp r4, #0", "a new line waits for its far point"),
        (0x0207B178, "bl {web_point}", "bl 0x01FFC37C", "swing and one-hand lines: hand, far end"),
        (0x0207B1D0, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B300, "bl {web_point}", "bl 0x01FFC37C", "lines to an enemy: hands, points of the enemy"),
        (0x0207B368, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B3F0, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B490, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B4F8, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x0207B58C, "bl {web_point}", "bl 0x01FFC37C", None),
        (0x02078B5C, "bl {hand_point}", "bl 0x01FFC37C", "the hero hanging from a line"),
        (0x0207332C, "bl {hand_point}", "bl 0x01FFC37C", "web pull hand, enemy held in the hands"),
        (0x020895F0, "bl {web_wave}", "mul r0, r2, r0", "wave of a flying line"),
    ]),
    ("""Mission threat meter at the original speed (cave source: caves/threat.s).""", [
        (0x0209822C, "bl {threat_gate}", "cmp r0, #0", None),
    ]),
    ("""Game clock at 30 Hz (cave source: caves/clock.s): timing windows of 70+ functions.""", [
        (0x0204D54C, "bl {clock_step}", "add r2, r2, #1", None),
    ]),
    ("""Launched and pulled characters (cave source: caves/mover.s).""", [
        (0x02089770, "bl {requests}", "mov r7, r0", "impulses"),
        (0x020897E4, "bl {time_factor}", "ldr r1, [r5, #0x3c]", "x ramp and position, y ramp and position"),
        (0x020897F0, "bl {time_factor}", "ldr r1, [r5, #0x3c]", None),
        (0x0208980C, "bl {time_factor}", "ldr r1, [r5, #0x3c]", None),
        (0x02089818, "bl {time_factor}", "ldr r1, [r5, #0x3c]", None),
        (0x0208981C, "bl {grav_pos}", "ldr r0, [r5, #0x24]", "gravity term of the y position"),
        (0x0208A328, "bl {continuous}", "bl 0x02089850", "ground friction"),
        (0x0208A428, "bl {continuous}", "bl 0x02089850", "edge damping"),
        (0x0202300C, "bl {hang_gate}", "sub r0, r0, #1", "apex hang"),
        (0x0207C518, "bl {hit_gate}", "bl 0x02070A38", "player attack hit check"),
        (0x0208AF78, "bl {floor_box}", "str ip, [sp, #0x10]", "floor query box"),
    ]),
    ("""Counters of one per original step (cave source: caves/once.s).""", [
        (0x0201B2D8, "bl {inc_r1}", "add r1, r1, #1", "enemy AI wait"),
        (0x02077070, "bl {inc_r1}", "add r1, r1, #1", "move steps"),
        (0x020771F0, "bl {inc_r1}", "add r1, r1, #1", None),
        (0x0207F33C, "bl {inc_r1}", "add r1, r1, #1", "hold steps"),
        (0x0207E0D0, "bl {inc_r1}", "add r1, r1, #1", None),
        (0x02088EC4, "bl {inc_r1}", "add r1, r1, #1", "web wobble"),
        (0x0204F694, "bl {inc_r1}", "add r1, r1, #1", "mission countdown: steps"),
        (0x0206C228, "bl {inc_r0}", "add r0, r0, #1", "move event steps"),
        (0x02079F2C, "bl {inc_r0}", "add r0, r0, #1", "web pull"),
        (0x0207BB10, "bl {inc_r0}", "add r0, r0, #1", "blink"),
        (0x02088E70, "bl {inc_r0}", "add r0, r0, #1", "web segments"),
        (0x02088EAC, "bl {inc_r0}", "add r0, r0, #1", None),
        (0x0205508C, "bl {inc_r0}", "add r0, r0, #1", "2D panel"),
        (0x020200B8, "bl {dec_r1}", "sub r1, r1, #1", "enemy health bar"),
        (0x02050D80, "bl {dec_r1}", "sub r1, r1, #1", "object stun"),
        (0x0202BEDC, "bl {dec_r0}", "sub r0, r0, #1", "boss aim and shots"),
        (0x0202C1E8, "bl {dec_r0}", "sub r0, r0, #1", None),
        (0x0202CCA0, "bl {dec_r0}", "sub r0, r0, #1", None),
        (0x0207EA38, "bl {dec_r0}", "sub r0, r0, #1", "move steps"),
        (0x02060604, "bl {dec_r0}", "sub r0, r0, #1", "message"),
        (0x02042468, "bl {dec_r0}", "sub r0, r0, #1", "camera hold"),
        (0x0201F47C, "blgt {dec_r0}", "subgt r0, r0, #1", "enemy countdowns"),
        (0x0201F4EC, "blgt {dec_r0}", "subgt r0, r0, #1", None),
        (0x0205623C, "blgt {dec_r0}", "subgt r0, r0, #1", "2D panel"),
        (0x0202E7EC, "blgt {dec_r1}", "subgt r1, r1, #1", "boss countdown"),
        (0x02026C20, "blne {dec_r0}", "subne r0, r0, #1", "enemy countdown"),
        (0x0207D36C, "bllt {inc_r0_r2}", "addlt r0, r2, #1", "move steps"),
        (0x02051634, "bl {inc_r1_r0}", "add r1, r0, #1", "object life"),
        (0x02055018, "bl {inc_r2_r1}", "add r2, r1, #1", "2D panel frames"),
        (0x0207BC90, "bl {dec_r0_flags}", "subs r0, r0, #1", "meter drain"),
        (0x0205DC2C, "bl {dec_r1_flags}", "subs r1, r1, #1", "interface countdown"),
        (0x0204F65C, "bleq {countdown_second}", "subeq r0, lr, #1", "mission countdown: seconds"),
        (0x0206C234, "bl {event_step}", "ldr r1, [r4, #0x3c4]", "move event"),
        (0x02050D90, "bl {stun_ramp}", "subs r0, r0, #0xa", "object stun: slow motion"),
        (0x0205F934, "bl {dec_r0_flags}", "subs r0, r0, #1", "interface panel countdown (60 steps)"),
        (0x0204D1BC, "bl {inc_r0}", "add r0, r0, #1", "interface fade frames (15 steps each)"),
        (0x0204D20C, "bl {inc_r0}", "add r0, r0, #1", None),
        (0x0204D290, "bl {inc_r0}", "add r0, r0, #1", None),
        (0x0204D2D8, "bl {inc_r0}", "add r0, r0, #1", None),
        (0x0204158C, "bl {inc_r1_r0}", "add r1, r0, #1", "camera shake: steps of each swing"),
        (0x02078D44, "bl {action_end}", "add r1, r0, #0x2d", "end of an action: 45 steps of the object's own counter"),
        (0x0204D568, "bleq {inc_r0}", "addeq r0, r0, #1", "world: elapsed steps"),
        (0x0204D584, "bl {step_r2}", "mov r2, #1", "mission time, best times"),
        (0x0204D5A4, "bl {inc_r2}", "add r2, r2, #1", "play time of the save"),
        (0x0204D610, "bl {dec_r0}", "sub r0, r0, #1", "world countdown"),
        (0x0209CEFC, "b {sprite_clock}", "ldr r0, [pc, #0xc]", "sprite animation and script waits"),
    ]),
]

# Only at 120.
SECTIONS_120 = [
    ("""Half-way pictures in the menus, the title, the pause and the story scenes (cave sources: caves/half.c,
caves/halfhooks.s): 60 steps a second as in the original, 120 pictures.""", [
        (0x02048A7C, "bl {half_sync}", "bl 0x020092E4", "wait of the VBlank sync"),
        (0x02015FD4, "bl {key_store}", "strh r2, [r0, #4]", "a sprite enters the list: whose it is"),
        (0x020144BC, "bl {key_part11}", "bl 0x02014320", "parts of a drawing"),
        (0x020147DC, "bl {key_part7}", "bl 0x02014320", None),
        (0x02014A48, "bl {key_part8}", "bl 0x02014320", None),
        (0x02013FB8, "bl {key_letter}", "bl 0x02015FB0", "letters"),
        (0x02014014, "bl {key_letter}", "bl 0x02015FB0", None),
    ]),
    ("""The web sight follows the stylus in every step (cave source: caves/halfhooks.s).""", [
        (0x02048870, "bl {pen_sample}", "bl 0x02048694", "sample of the touch screen"),
        (0x0207C254, "bl {pen_x}", "ldr r0, [r4]", "place of the sight"),
        (0x0207C264, "bl {pen_y}", "ldr r0, [r4, #4]", None),
    ]),
]


def sections(F):
    return SECTIONS + (SECTIONS_120 if F == 4 else [])


HEADER = {
    2: """\
# Action Replay codes for this game: "ADDRESS VALUE" in hex, one per line.
# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>
# Generated by notes/build_codes.py 2 from caves/*.s and its patch list: edit those, then rebuild.
""",
    4: """\
# Action Replay codes for this game: "ADDRESS VALUE" in hex, one per line.
# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>
# Generated by games/sm3/notes/build_codes.py 4 from games/sm3/caves/*.s and its patch list: edit
# those, then rebuild. 120 fps in WideMelon 120 (the caves ask for 120 Hz, register 0x04FFFA80);
# 60 fps where that register does not exist.
"""}


def half():
    """The C block: ([(address, word)], {name: address}). Needs a clang that knows ARM (Apple's does)."""
    def run(*a):
        r = subprocess.run(a, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr)
        return r.stdout
    gnu = "/opt/homebrew/bin/arm-none-eabi-"
    with tempfile.TemporaryDirectory() as t:
        objs = []
        for f in HALF_FILES:
            objs.append(f"{t}/{f}.o")
            src = os.path.join(CAVES, f)
            if f.endswith(".s"):
                run(gnu + "as", "-mcpu=arm946e-s", src, "-o", objs[-1])
            else:
                run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-O2", "-ffreestanding", "-fomit-frame-pointer",
                    "-fno-builtin", "-fno-unroll-loops", "-fno-vectorize", "-fno-jump-tables", "-Wall", "-c", src, "-o", objs[-1])
        with open(f"{t}/ld", "w") as f:
            f.write("SECTIONS { . = %#x; .text : { *(.text .text.* .rodata .rodata.*) CODEEND = .; }\n" % HALF
                    + "KEY = %#x; PEN = KEY + 8; H = KEY + 0x10; KEYS = KEY + 0x40; PLACES = KEYS + 0x440; OLDKEY = PLACES + 0x440; OLDPLACE = OLDKEY + 0x400; OLD = OLDPLACE + 0x400;\n" % HALF_DATA
                    + "HALF = OLD + 0x800; DATAEND = HALF + 0x800; /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }")
        run(gnu + "ld", "-T", f"{t}/ld", "-o", f"{t}/a.elf", *objs)
        run(gnu + "objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin")
        names = {q[2]: int(q[0], 16) for q in (l.split() for l in run(gnu + "nm", f"{t}/a.elf").splitlines())
                 if len(q) == 3 and q[2][0] != "$"}
        b = open(f"{t}/a.bin", "rb").read()
    if names["CODEEND"] > HALF_DATA or names["DATAEND"] > HALF_END:
        raise SystemExit("the half-way caves do not fit")
    return [(HALF + i, int.from_bytes(b[i:i + 4], "little")) for i in range(0, len(b), 4)], names


def block(F, bench=0):
    """The caves as one block: ([(address, word)], {label: address})."""
    src = f".equ F, {F}\n.equ BENCH, {bench}\n.equ VARS, {VARS:#x}\n" + "\n".join(open(os.path.join(CAVES, f)).read() for f in FILES)
    names = sorted({n for _, items in SECTIONS for _, new, _, _ in items if isinstance(new, str)
                    for n in [new[new.find("{") + 1:new.find("}")]] if "{" in new})
    words = assemble(BASE, src + "\n.align 2\n" + "\n".join(f".word {n}" for n in names))
    table = words[-len(names):]
    return words[:-len(names)], {n: v for n, (_, v) in zip(names, table)}


def verify(F):
    """Every site must hold the instruction the list says."""
    if not os.path.exists(ROM):
        print("no ROM: original instructions not checked")
        return
    rom = open(ROM, "rb").read()
    off, _, base, size = struct.unpack_from("<4I", rom, 0x20)
    for _, items in sections(F):
        for addr, _, was, _ in items:
            if was:
                (_, w), = assemble(addr, was)
                got, = struct.unpack_from("<I", rom, off + addr - base)
                if w != got:
                    raise SystemExit(f"{addr:08X}: expected {was} ({w:08X}), the ROM has {got:08X}")


def render(F, bench=0):
    words, labels = block(F, bench)
    if words[-1][0] >= END:
        raise SystemExit("the caves do not fit")
    extra = []
    if F == 4:
        extra, names = half()
        labels.update(names)
    seen = {}
    # one assembly for all sites is much faster than one each
    todo = [(a, new.format(**{k: hex(v) for k, v in labels.items()})) for _, items in sections(F)
            for a, new, _, _ in items if isinstance(new, str)]
    for a, text in todo:
        op, target = text.split()
        seen[a] = {"bl": 0xEB000000, "b": 0xEA000000, "bleq": 0x0B000000, "blne": 0x1B000000, "blgt": 0xCB000000,
                   "bllt": 0xBB000000}[op] | (int(target, 16) - a - 8 >> 2) & 0xFFFFFF
    assert len(seen) == len(todo), "two patches write the same address"
    out = [HEADER[F], f"## Caves: {', '.join('caves/' + f for f in FILES)}"]
    # zero words are left out: the area is zero already
    out += [f"{a:08X} {v:08X}" for a, v in words if v]
    if extra:
        out += ["", f"## Caves of the half-way pictures: {', '.join('caves/' + f for f in HALF_FILES)}"]
        out += [f"{a:08X} {v:08X}" for a, v in extra if v]
    for title, items in sections(F):
        out += [""] + ["## " + t for t in title.split("\n")]
        for a, new, was, note in items:
            out += [f"# {note}"] if note else []
            out.append(f"{a:08X} {(seen[a] if a in seen else new):08X}" + (f"   # was {was}" if was else ""))
    return "\n".join(out) + "\n"


def code_lines(text):
    return [c.upper() for c in (raw.split("#", 1)[0].strip() for raw in text.splitlines()) if c]


def make_bench(F):
    """out/sm3bench<F>/: the tests of games/sm3 at factor F for tools/test.py. DeSmuME always refreshes at
    60 Hz and has no speed register, so the 120 build is made to run its 4 steps regardless."""
    src, out = os.path.join(ROOT, "games", "sm3"), os.path.join(ROOT, "out", f"sm3bench{F}")
    os.makedirs(os.path.join(out, "tests"), exist_ok=True)
    open(os.path.join(out, "codes.txt"), "w").write(render(F, 1))
    shutil.copy(os.path.join(src, "game.json"), out)
    if not os.path.exists(os.path.join(out, "states")):
        os.symlink(os.path.join(src, "states"), os.path.join(out, "states"))
    for path in glob.glob(os.path.join(src, "tests", "*.json")):
        spec = json.load(open(path))
        if spec.get("axis") == "steps":
            spec["frames"] = spec["frames"] * F // 2
            spec["factor"] = F
        elif F == 4:                # keys in frames (2 per original step): the same moments in steps
            spec.update(axis="steps", inputs_in_steps=True, counter="02133CB8", factor=F, frames=spec["frames"] * 2)
            spec["inputs"] = [[a // 2, max(1, n // 2), k] for a, n, k in spec["inputs"]]
        json.dump(spec, open(os.path.join(out, "tests", os.path.basename(path)), "w"), indent=2)
    print(f"tools/test.py {os.path.relpath(out, ROOT)}/tests/<test>.json")


def main():
    F = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if F not in (2, 4):
        raise SystemExit("factor must be 2 or 4")
    out = os.path.join(ROOT, "games", "sm3" if F == 2 else "sm3120", "codes.txt")
    verify(F)
    if "--bench" in sys.argv:
        make_bench(F)
        return
    text = render(F)
    n = len(code_lines(text))
    if "--check" in sys.argv:
        old = open(out).read()
        same = code_lines(old) == code_lines(text)
        print(f"factor {F}: {n} codes, {'IDENTICAL to' if same else 'DIFFERENT from'} {os.path.relpath(out, ROOT)}")
        if not same:
            print("\n".join(difflib.unified_diff(code_lines(old), code_lines(text), "current", "built", lineterm="", n=0)))
            raise SystemExit(1)
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(text)
    print(f"factor {F}: {n} codes -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    main()
