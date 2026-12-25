"""Build the Web of Shadows codes from the cave sources (caves/*.s) and the patch list below.

    .venv/bin/python games/wos/notes/build_codes.py 2      # 60 fps -> games/wos/codes.txt
    .venv/bin/python games/wos/notes/build_codes.py 4      # 120 fps (WideMelon 120) -> games/wos120/codes.txt
    .venv/bin/python games/wos/notes/build_codes.py 2 --check   # compare with the codes.txt there, write nothing

F = game steps per original step. The original game runs a fixed step at 30 per second (2 VBlanks a
step); the patch runs F times as many steps (F = 2: 60 fps on a 60 Hz display; F = 4: 120 fps on
WideMelon 120's 120 Hz display), so per step: speeds / F, accelerations / F^2, step counters x F
(or counted one step in F). The caves get F and SH = log2(F) as assembler symbols.

Rounding: values round to the nearest integer (halves up), except where the 60 fps patch chose
otherwise ("v60" below: kept so the 60 fps codes stay as delivered). The script prints every value
that does not divide exactly and how it was rounded.
"""
import math
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

GAME = os.path.join(ROOT, "games", "wos")
CAVES = os.path.join(GAME, "caves")
T = 0x021341F4  # physics constant table (filled at runtime: the codes rewrite it every frame)
G = 0x0237069C  # our fixed copy of the global step counter (caves/gcopy.s)

# ---------------------------------------------------------------- caves
# (base address, file, factors it is built for)
CAVE_FILES = [
    (0x02370400, "ramp.s", (2, 4)),
    (0x02370440, "knockback.s", (2, 4)),
    (0x02370500, "timers.s", (2, 4)),
    (0x02370880, "hang120.s", (4,)),
    (0x023708A0, "enemymove.s", (2, 4)),
    (0x023706A0, "air.s", (2, 4)),
    (0x023706AC, "limiter.s", (2,)),
    (0x02370740, "backjump.s", (2, 4)),
    (0x023707B0, "enemy.s", (2, 4)),
    (0x02370800, "crate.s", (2, 4)),
    (0x02370860, "lerp.s", (2, 4)),
    (0x023709E0, "smtimers.s", (2, 4)),
    (0x02370A20, "gcopy.s", (2, 4)),
    (0x02370A40, "falltime.s", (2, 4)),
    (0x02370A80, "velread.s", (2, 4)),
    (0x02370B20, "minigame.s", (2, 4)),
    (0x02370C80, "projectile.s", (2, 4)),
]


def cave(base, name, F):
    """Assembled words of a cave file. Zero words are left out: they are padding (`.org`) in the
    cave area, which is zero already (no cave has a zero instruction or literal)."""
    src = f".equ F, {F}\n.equ GCOPY, {G:#x}\n.equ SH, {int(math.log2(F))}\n.equ FRIC, {int(4096 * 2 ** (-1 / F))}\n" + open(os.path.join(CAVES, name)).read()
    return [(a, v, f"cave {name}") for a, v in assemble(base, src) if v]


# ---------------------------------------------------------------- direct patches
# Each entry: (address, original word, kind, what). Kinds:
#   ("hook", "bl 0x...")    instruction that calls a cave (the cave scales; the patch is the same
#                           at every F except where it names F-dependent code)
#   ("asm", template, f)    instruction template with "{}" filled by f(F)
#   "speed"                 table/literal value / F (distances per step, impulses, speed
#                           thresholds and caps; also ramp steps, which cave CA divides by F again)
#   "accel"                 / F^2 (gravity, drag, accelerations added every step)
#   "same"                  written with the original value (an old change undone; harmless)
#   ("value", f)            f(F) directly (special cases, see the note)
# Optional 5th item: {"v60": value at F = 2 when the delivered 60 fps code rounded otherwise},
# {"only": F} for a patch that exists only at that factor.
def steps(n):            # a step count n that the 60 fps patch doubled: n x F
    return lambda F: n * F


def steps_incl(n, extra=0):  # "counter > n ends it" with the counter starting at 0: the original
    # lasts n+1 steps (+extra); at F the counter must pass F*(n+1+extra)-1
    return lambda F: F * (n + 1 + extra) - 1


SH = lambda F: int(math.log2(F))  # noqa: E731

# A vy written every step just before gravity (921 per step, 230 / 58 at F = 2 / 4) is subtracted:
# what must scale is the result, (v - 921) / F, not v. Unscaled, an air attack climbed (942 - 230)
# or (942 - 58) every step instead of 21: Spider-Man floated up while hitting.
# Drag d (of 4096) applied every step as v -= v x d: the same loss after F steps.
DRAG = lambda d: lambda F: 4096 - round(4096 * (1 - d / 4096) ** (1 / F))  # noqa: E731
KEEP = lambda k: lambda F: round(4096 * (k / 4096) ** (1 / F))  # v = v x k every step  # noqa: E731
HOVER = lambda v: lambda F: (round((v - 921) / F) + {2: 230, 4: 58}[F]) & 0xFFFFFFFF  # noqa: E731


PATCHES = [
    # Limiter (caves/limiter.s)
    (0x020067BC, 0xE3500002, ("hook", "bl 0x023706C0"), "limiter: cmp r0,#2 -> gate (1 VBlank in gameplay, 2 when G stalls)", {"only": 2}),
    (0x020067CC, 0xE3500002, ("hook", "bl 0x023706AC"), "limiter: second cmp r0,#2 -> gate threshold", {"only": 2}),
    # Per-step time delta used by animations (64-bit value >> 12 becomes >> (12 + log2 F))
    (0x02013010, 0xE1A01623, ("asm", "lsr r1, r3, #{}", lambda F: 12 + SH(F)), "animation time delta / F (low word)"),
    (0x02013014, 0xE1811A02, ("asm", "orr r1, r1, r2, lsl #{}", lambda F: 20 - SH(F)), "animation time delta / F (high word)"),
    (0x0201304C, 0xE1A01623, ("asm", "lsr r1, r3, #{}", lambda F: 12 + SH(F)), "animation time delta / F, twin (low word)"),
    (0x02013050, 0xE1811A02, ("asm", "orr r1, r1, r2, lsl #{}", lambda F: 20 - SH(F)), "animation time delta / F, twin (high word)"),
    # Waits found by listing every "x = x - 1" kept in memory (one step in F, caves/enemy.s)
    (0x02080328, 0x12400001, ("hook", "blne 0x023707C0"), "wait, an enemy group (caller 0x0207FEB8): +0x10E, 30 steps: one step in F"),
    (0x02080384, 0x12400001, ("hook", "blne 0x023707C0"), "wait, an enemy group: +0x11E: one step in F"),
    (0x02080434, 0x12400001, ("hook", "blne 0x023707C0"), "wait, an enemy group: +0x11C, 240 steps: one step in F"),
    (0x02080458, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, an enemy group: +0x11D: one step in F"),
    (0x02080468, 0x12400001, ("hook", "blne 0x023707C0"), "wait, an enemy group: +0x11C: one step in F"),
    (0x02080494, 0x12400001, ("hook", "blne 0x023707C0"), "wait, an enemy group: eight waits +0x113, 72 steps: one step in F"),
    (0x02080554, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, an enemy group: life of a request +0xC: one step in F"),
    (0x0208FE30, 0x12400001, ("hook", "blne 0x023707C0"), "wait, enemy: before an attack, brain+0xA8: one step in F"),
    (0x0208FE70, 0x12400001, ("hook", "blne 0x023707C0"), "wait, enemy: before an attack, brain+0xA8: one step in F"),
    (0x02093548, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, enemy: before an attack, brain+0xA8, 12 steps: one step in F"),
    (0x020B3428, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, hero: hit pause of the other one, +0x20: one step in F"),
    (0x020B3450, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, hero: hit pause of the other one, +0x20: one step in F"),
    (0x020B4354, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, hero: +0x8C: one step in F"),
    (0x020B4364, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, hero: +0x8D: one step in F"),
    (0x020B4374, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, hero: +0x8E: one step in F"),
    (0x020B43B0, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, hero: +0x8A, 60 steps until the list +0x4C is forgotten: one step in F"),
    (0x020B445C, 0x12400001, ("hook", "blne 0x023707C0"), "wait, hero: +0x94: one step in F"),
    (0x020B44AC, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, hero: +0x95, 40 steps: one step in F"),
    (0x020C9E00, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, hero: +0x8B, squash of 8 steps: one step in F"),
    (0x02045D4C, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x1AC: one step in F"),
    (0x0204609C, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x1A4: one step in F"),
    (0x0204C514, 0x12400001, ("hook", "blne 0x023707C0"), "wait, object in the world: +0x24: one step in F"),
    (0x0204EE10, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x80: one step in F"),
    (0x02056A20, 0xA2400001, ("hook", "blge 0x023707C0"), "wait, object in the world: +0x150: one step in F"),
    (0x02056A3C, 0xA2400001, ("hook", "blge 0x023707C0"), "wait, object in the world: +0x14C: one step in F"),
    (0x0205A1A8, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x1A8: one step in F"),
    (0x0205EB48, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x58: one step in F"),
    (0x020651C4, 0xE2400001, ("hook", "bl 0x023707C0"), "wait, object in the world: +0x354: one step in F"),
    (0x0206D230, 0x12400001, ("hook", "blne 0x023707C0"), "wait, object in the world: +0x1E0: one step in F"),
    (0x020D50CC, 0xC2400001, ("hook", "blgt 0x023707C0"), "wait, object in the world: +0x210: one step in F"),
    (0x02092F50, 0xE2800001, ("hook", "bl 0x02370A40"), "count up, enemy: burst delay brain+0x7C grows at random: one step in F (caves/falltime.s)"),
    (0x0209F918, 0xE2800001, ("hook", "bl 0x02370A40"), "count up, enemy: +0xB0 grows: one step in F (caves/falltime.s)"),
    (0x020BDCB4, 0xE2800001, ("hook", "bl 0x02370A40"), "count up, hero: idle for a long time, +0x96: one step in F (caves/falltime.s)"),
    (0x020BE1A4, 0xE2800001, ("hook", "bl 0x02370A40"), "count up, hero: +0x92 in the state after a landing: one step in F (caves/falltime.s)"),
    (0x020C3380, 0xE2800001, ("hook", "bl 0x02370A40"), "count up, hero: rounds +0x8F: one step in F (caves/falltime.s)"),
    (0x020C33B8, 0x12800001, ("hook", "blne 0x02370A40"), "count up, hero: rounds +0x8F: one step in F (caves/falltime.s)"),
    # Timers
    # Pickups (health orbs), class 0x0212D510, update 0x0205402C / 0x020559F8, table 0x0212D13C
    (0x02054250, 0x03A00005, ("asm", "moveq r0, #{}", steps(5)), "pickup: 5 slow steps before it settles (+0x10C)"),
    (0x02054C60, 0xC2400001, ("hook", "blgt 0x023707C0"), "pickup +0x10C countdown while slow: one step in F"),
    (0x020541F4, 0x12400001, ("hook", "blne 0x023707C0"), "pickup +0x10C countdown: one step in F"),
    (0x02056048, 0xC2400001, ("hook", "blgt 0x023707C0"), "pickup life +0x150 (300 steps): one step in F"),
    (0x0205616C, 0xC2400001, ("hook", "blgt 0x023707C0"), "pickup +0x14C countdown: one step in F"),
    (0x02056180, 0xA2400001, ("hook", "blge 0x023707C0"), "pickup +0x158 (steps before it flies to the hero): one step in F"),
    (0x02057B18, 0xE5941000, ("hook", "bl 0x02370C80"), "projectile launch vx / F (caves/projectile.s)"),
    (0x02057B24, 0xE5942004, ("hook", "bl 0x02370C8C"), "projectile launch vy / F (caves/projectile.s)"),
    (0x020581E4, 0xC3A00003, ("asm", "movgt r0, #{}", steps(3)), "projectile: 3 steps left after touching"),
    (0x0205E308, 0xE2500001, ("hook", "b 0x02370500"), "countdown timer: subs r0,r0,#1 -> count one step in F (caves/timers.s)"),
    (0x0206E5C0, 0xE3A0000A, ("asm", "mov r0, #{}", steps(10)), "crate pickup: interpolation countdown crate+0x20C, 10 steps x F"),
    (0x0206F14C, 0xE3A01905, ("asm", "mov r1, #0x{:X}", lambda F: 0x14000 * F), "crate pickup: interpolation divisor D (0x200 case) x F"),
    (0x0206F16C, 0xE3A01A0A, ("asm", "mov r1, #0x{:X}", lambda F: 0xA000 * F), "crate pickup: interpolation divisor D x F"),
    (0x0206FCEC, 0xE5960108, ("hook", "bl 0x02370800"), "crate launch velocity / F (caves/crate.s)"),
    (0x02070A40, 0x00000399, "accel", "gravity literal 921 (not the hero's)"),
    (0x0207325C, 0xE1DD16D8, ("hook", "bl 0x02370860"), "smooth-move routine 0x02073098: n steps x F (caves/lerp.s)"),
    (0x02073278, 0xE1DD06D8, ("hook", "bl 0x02370870"), "smooth-move routine 0x02073098: n steps x F, twin"),
    (0x020743CC, 0xE2400001, ("hook", "bl 0x023707C0"), "hit pause of every object (byte +0x20): counts one step in F"),
    (0x020742C4, 0xE5900000, ("hook", "bl 0x02370990"), "ground friction vx / 2 per step -> vx * 2^(-1/F) (caves/enemymove.s)"),
    (0x02075A8C, 0xE2400001, ("hook", "bl 0x023707C0"), "camera track node duration: count one step in F (caves/enemy.s)"),
    (0x0208BADC, 0xC2400001, ("hook", "b 0x02370540"), "enemy wait between attacks obj+0x80: count one step in F (caves/timers.s)"),
    (0x02090B30, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy AI countdown brain+0x7C: count one step in F"),
    (0x0209201C, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy AI countdown brain+0x7C, second site"),
    (0x02092134, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy AI countdown brain+0x7C, third site"),
    (0x02093BBC, 0x00000399, "accel", "gravity literal 921"),
    # An enemy group follows the hero's position with an ease of 1/75 of the distance per step (0x02082E60); it decides
    # when a waiting enemy joins the fight. A divisor of 75 F gives the same curve (error < 0.3 % of the distance).
    (0x02082F54, 0xE3A0204B, ("asm", "mov r2, #{}", steps(75)), "enemy group: ease of its centre to the hero, x"),
    (0x02082F9C, 0xE3A0004B, ("asm", "mov r0, #{}", steps(75)), "enemy group: ease of its centre to the hero, y"),
    # Enemy in the air that aims at its target: vx = distance / 8 per step -> 1 / (1 - (7/8)^(1/F))
    (0x0209D850, 0xE3A00008, ("asm", "mov r0, #{}", lambda F: round(1 / (1 - (7 / 8) ** (1 / F)))), "enemy state 50: vx = distance / 8"),
    (0x020A3788, 0xE3A00008, ("asm", "mov r0, #{}", lambda F: round(1 / (1 - (7 / 8) ** (1 / F)))), "big enemy, same state: vx = distance / 8"),
    # Enemy AI: a run has to last 8 steps before the attack out of it; how far ahead it aims when it jumps
    (0x0208DFE4, 0xE3500008, ("asm", "cmp r0, #{}", steps(8)), "enemy AI: attack out of a run after 8 steps"),
    (0x020AEFE0, 0xE3500008, ("asm", "cmp r0, #{}", steps(8)), "big enemy AI: attack out of a run after 8 steps"),
    (0x0208FCB4, 0xE3A00A02, ("asm", "mov r0, #{}", lambda F: 0x2000 * F), "enemy AI: aims at least 2 steps ahead"),
    (0x0208FCC8, 0xE3560A02, ("asm", "cmp r6, #{}", lambda F: 0x2000 * F), "enemy AI: aims at least 2 steps ahead"),
    (0x020A11F0, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "big enemy hit: state counter > 8"),
    (0x020AFCA0, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "big enemy hit (2): state counter > 8"),
    # Enemy speeds written as constants
    (0x02097548, 0xE3A02A01, ("asm", "mov r2, #{}", lambda F: 0x1000 // F), "enemy that bounces off a wall: vy at least 0x1000"),
    (0x02097568, 0xE3500A01, ("asm", "cmp r0, #{}", lambda F: 0x1000 // F), "enemy that bounces off a wall: vy at least 0x1000"),
    (0x02098F98, 0xE3A01A02, ("asm", "mov r1, #{}", lambda F: 0x2000 // F), "enemy that swings out of a wall: vx 0x2000"),
    (0x02099054, 0xE3A01A02, ("asm", "mov r1, #{}", lambda F: 0x2000 // F), "enemy that swings out of a wall: vy 0x2000"),
    (0x020986DC, 0xE5910024, ("hook", "bl 0x023709C0"), "enemy walk speed after landing / F (caves/enemymove.s)"),
    (0x0209ED18, 0xE5903044, ("hook", "b 0x023708A0"), "enemy ramp vx: target / F, step / F^2 (caves/enemymove.s)"),
    (0x0209ED60, 0xE5903044, ("hook", "b 0x02370920"), "enemy ramp vy: target / F, step / F^2 (caves/enemymove.s)"),
    (0x02094D54, 0xE5810018, ("hook", "bl 0x02370440"), "enemy knockback vx / F (caves/knockback.s)"),
    (0x02094D5C, 0xE581001C, ("hook", "bl 0x02370450"), "enemy knockback vy / F"),
    (0x02098314, 0xE5911024, ("hook", "bl 0x023707B0"), "enemy jump impulse / F (caves/enemy.s)"),
    (0x020B2018, 0xE3E01FE6, ("asm", "mvn r1, #{}", lambda F: round_half_up(921 / F**2) - 1), "gravity -921 (mvn) in the per-state gravity switch: / F^2"),
    (0x020B2080, 0x00000399, "accel", "gravity literal 921 (per-state gravity switch)"),
    (0x020B3E40, 0xE5831018, ("hook", "bl 0x02370570"), "launch vector on death vx / F (caves/knockback.s)"),
    (0x020B3E4C, 0xE583201C, ("hook", "bl 0x02370580"), "launch vector on death vy / F"),
    # Enemy state machines and brains (0x0208B000..0x020B2FFF): state counter (+8) compares, countdowns,
    # fall counter.
    (0x0208BD4C, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, wait obj+0x7C: counts one step in F"),
    (0x0208BF14, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208C068, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208C14C, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208C1B0, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208C214, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208C338, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x0208CAF0, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, idle wait obj+0x78: counts one step in F"),
    (0x02092754, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x02093280, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, burst delay brain+0x7C: counts one step in F"),
    (0x02093B84, 0xE3510017, ("asm", "cmp r1, #{}", steps(23)), "enemy state counter >= 23"),
    (0x02093D74, 0xE3500010, ("asm", "cmp r0, #{}", steps(16)), "enemy state counter >= 16"),
    (0x020946F0, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x02094E28, 0xE0810640, ("asm", "add r0, r1, r0, asr #{}", lambda F: 12 - SH(F)), "enemy hit while falling: fall counter += speed / gravity, speed is / F"),
    (0x0209577C, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x7C: counts one step in F"),
    (0x02095790, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, state machine byte +0x7D: counts one step in F"),
    (0x020957E8, 0x12800001, ("hook", "blne 0x02370A40"), "enemy fall counter +0x7E: counts one step in F, 35 steps or more killed on landing (caves/falltime.s)"),
    (0x02095B14, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x02095B78, 0xE3500064, ("asm", "cmp r0, #{}", steps(100)), "enemy state counter < 100"),
    (0x02095B84, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x02095C78, 0xE351002D, ("asm", "cmp r1, #{}", steps(45)), "enemy state counter >= 45"),
    (0x02095C90, 0xE351001B, ("asm", "cmp r1, #{}", steps(27)), "enemy state counter < 27"),
    (0x02095D18, 0xE351000A, ("asm", "cmp r1, #{}", steps(10)), "enemy state counter < 10"),
    (0x02096128, 0xE3500008, ("asm", "cmp r0, #{}", steps(8)), "enemy state counter < 8"),
    (0x020969E8, 0xE351000A, ("asm", "cmp r1, #{}", steps(10)), "enemy state counter < 10"),
    (0x02097214, 0xE5D1004C, ("hook", "bl 0x02370A60"), "enemy state 46: duration from the enemy type (caves/falltime.s)"),
    (0x02097328, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x02097348, 0xE3500007, ("asm", "cmp r0, #{}", steps(7)), "enemy state counter >= 7"),
    (0x02097410, 0xE350000F, ("asm", "cmp r0, #{}", steps(15)), "enemy state counter >= 15"),
    (0x02097514, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x02097724, 0x13A0303C, ("asm", "movne r3, #{}", steps(60)), "enemy state counter limit 60"),
    (0x02097728, 0x03A0301E, ("asm", "moveq r3, #{}", steps(30)), "enemy state counter limit 30"),
    (0x020977F8, 0xE3510009, ("asm", "cmp r1, #{}", steps(9)), "enemy state counter >= 9"),
    (0x020997C4, 0xE3500001, ("asm", "cmp r0, #{}", steps(1)), "enemy state counter == 1"),
    (0x02099AFC, 0xE3500011, ("asm", "cmp r0, #{}", steps(17)), "enemy state counter < 17"),
    (0x02099C04, 0xE3500017, ("asm", "cmp r0, #{}", steps_incl(23)), "enemy state counter <= 23"),
    (0x0209A00C, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "enemy state counter <= 2"),
    (0x0209ABDC, 0xE2871019, ("asm", "add r1, r7, #{}", steps(25)), "enemy state counter == 25, 50, 75"),
    (0x0209AD48, 0xE2877019, ("asm", "add r7, r7, #{}", steps(25)), "enemy state counter == 25, 50, 75 (loop step)"),
    (0x0209AD58, 0xE3500064, ("asm", "cmp r0, #{}", steps(100)), "enemy state counter < 100"),
    (0x0209B3B4, 0xE3500020, ("asm", "cmp r0, #{}", steps(32)), "enemy state counter == 32"),
    # Enemies on walls turn corners with a copy of the hero's function (0x020BF330): the same six numbers.
    (0x0209CD98, 0xE3500005, ("asm", "cmp r0, #{}", lambda F: 5 * F), "enemy on a wall, corner: first half lasts 5 steps: 5 x F"),
    (0x0209CE28, 0xE2634005, ("asm", "rsb r4, r3, #{}", lambda F: 5 * F), "enemy corner, first half: move remaining / (5 - counter): 5 x F"),
    (0x0209CEFC, 0xE2634005, ("asm", "rsb r4, r3, #{}", lambda F: 5 * F), "enemy corner, first half (other directions): 5 x F"),
    (0x0209CFBC, 0xE3500009, ("asm", "cmp r0, #{}", lambda F: 10 * F - 1), "enemy corner: second half until counter 9: 10 x F - 1"),
    (0x0209D010, 0xE263400A, ("asm", "rsb r4, r3, #{}", lambda F: 10 * F), "enemy corner, second half: move remaining / (10 - counter): 10 x F"),
    (0x0209D0BC, 0xE263400A, ("asm", "rsb r4, r3, #{}", lambda F: 10 * F), "enemy corner, second half (other directions): 10 x F"),
    (0x0209E7F4, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x0209EAAC, 0xE3500023, ("asm", "cmp r0, #{}", steps(35)), "enemy state counter < 35"),
    (0x0209ED00, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x0209F9A0, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x80: counts one step in F"),
    (0x0209FBA4, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020A0EB8, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020A11E4, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020A172C, 0xE0810640, ("asm", "add r0, r1, r0, asr #{}", lambda F: 12 - SH(F)), "enemy hit while falling: fall counter += speed / gravity, speed is / F"),
    (0x020A213C, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x90: counts one step in F"),
    (0x020A2184, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "enemy state counter <= 8"),
    (0x020A221C, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x91: counts one step in F"),
    (0x020A2258, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020A3A28, 0xE3500012, ("asm", "cmp r0, #{}", steps(18)), "enemy state counter == 18"),
    (0x020A3E00, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x84: counts one step in F"),
    (0x020A3E1C, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x80: counts one step in F"),
    (0x020A3F90, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020A40A8, 0xE3500009, ("asm", "cmp r0, #{}", steps(9)), "enemy state counter == 9"),
    (0x020A4110, 0xE3500019, ("asm", "cmp r0, #{}", steps(25)), "enemy state counter == 25"),
    (0x020A578C, 0xE350003C, ("asm", "cmp r0, #{}", steps(60)), "enemy brain counter +0x78 >= 60"),
    (0x020A68AC, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020A7EF4, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020A83B0, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020AAB38, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "enemy state counter <= 3"),
    (0x020AAC98, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "enemy state counter <= 8"),
    (0x020AB13C, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020AB328, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020AB5D0, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "enemy state counter <= 2"),
    (0x020AB8CC, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "enemy state counter <= 5"),
    (0x020AC0E8, 0xE2800001, ("hook", "bl 0x02370A40"), "attack sequence counter +0xAC: counts one step in F (caves/falltime.s)"),
    (0x020AC130, 0xE2800001, ("hook", "bl 0x02370A40"), "attack sequence counter +0xAC: counts one step in F (caves/falltime.s)"),
    (0x020AC1C4, 0xE2800001, ("hook", "bl 0x02370A40"), "attack sequence counter +0xAC: counts one step in F (caves/falltime.s)"),
    (0x020AC264, 0xE2800001, ("hook", "bl 0x02370A40"), "attack sequence counter +0xAC: counts one step in F (caves/falltime.s)"),
    (0x020AC2BC, 0xE2800001, ("hook", "bl 0x02370A40"), "attack sequence counter +0xAC: counts one step in F (caves/falltime.s)"),
    (0x020AC73C, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "enemy state counter <= 2"),
    (0x020ACA98, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "enemy state counter <= 8"),
    (0x020ACEAC, 0xE3500023, ("asm", "cmp r0, #{}", steps(35)), "enemy state counter < 35"),
    (0x020ACFF0, 0xE3510001, ("asm", "cmp r1, #{}", steps_incl(1)), "enemy state counter <= 1"),
    (0x020AD144, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, state machine byte +0x8B: counts one step in F"),
    (0x020AE23C, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x80: counts one step in F"),
    (0x020AE3D8, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy countdown, brain+0x7C: counts one step in F"),
    (0x020AF37C, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy countdown, brain+0x78: counts one step in F"),
    (0x020AFA40, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020AFC94, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020B00D4, 0xE0810640, ("asm", "add r0, r1, r0, asr #{}", lambda F: 12 - SH(F)), "enemy hit while falling: fall counter += speed / gravity, speed is / F"),
    (0x020B0AC0, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x88: counts one step in F"),
    (0x020B0AD0, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x89: counts one step in F"),
    (0x020B0B18, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "enemy state counter <= 8"),
    (0x020B0BB0, 0x12400001, ("hook", "blne 0x023707C0"), "enemy countdown, state machine byte +0x8A: counts one step in F"),
    (0x020B0BEC, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020B2684, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020B38AC, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "enemy state counter > 1"),
    (0x020B4308, 0xEB006D7E, ("hook", "bl 0x02370A04"), "hero input buffer +0x28: entries age once per original step (caves/smtimers.s)"),
    (0x020B437C, 0xE1D409D0, ("hook", "bl 0x023709E0"), "hero air attack lockout byte +0x90 (10 steps after an air attack): counts once per original step (caves/smtimers.s)"),
    (0x020B5958, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "dodge (state 53): cancel allowed after counter > 8"),
    (0x020B5A48, 0xE3510008, ("asm", "cmp r1, #{}", steps_incl(8)), "dodge (state 53): ends after counter > 8"),
    (0x020B7B68, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "shoot web (state 30): gives up after counter > 4"),
    (0x020BAF04, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "wall run (handler 0x020BAEF8): ends after counter > 4"),
    (0x020BAF38, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "wall run: same limit"),
    (0x020BAF50, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "wall run: same limit"),
    (0x020BAFC8, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "wall run: same limit"),
    (0x020B9C84, 0xE351000A, ("asm", "cmp r1, #{}", lambda F: 10 * F), "wall crawl corner (states 11-14) ends when the state counter reaches 10: 10 x F"),
    (0x020BF344, 0xE3500005, ("asm", "cmp r0, #{}", lambda F: 5 * F), "wall crawl corner: first half lasts 5 steps (state counter < 5): 5 x F"),
    (0x020BF3A0, 0xE2634005, ("asm", "rsb r4, r3, #{}", lambda F: 5 * F), "wall crawl corner, first half: move remaining / (5 - counter): 5 x F"),
    (0x020BF474, 0xE2634005, ("asm", "rsb r4, r3, #{}", lambda F: 5 * F), "wall crawl corner, first half (other directions): 5 x F"),
    (0x020BF534, 0xE3500009, ("asm", "cmp r0, #{}", lambda F: 10 * F - 1), "wall crawl corner: second half until counter 9 (then snap = remaining / 1): 10 x F - 1"),
    (0x020BF588, 0xE263400A, ("asm", "rsb r4, r3, #{}", lambda F: 10 * F), "wall crawl corner, second half: move remaining / (10 - counter): 10 x F"),
    (0x020BF634, 0xE263400A, ("asm", "rsb r4, r3, #{}", lambda F: 10 * F), "wall crawl corner, second half (other directions): 10 x F"),
    (0x020BF838, 0xE590103C, ("hook", "bl 0x023706A0"), "air state entry: max air speed T+0x3C / F (caves/air.s)"),
    (0x020BF9E8, 0xE591003C, ("hook", "bl 0x02370740"), "back jump entry vx: T+0x3C / F (caves/backjump.s)"),
    (0x020C1614, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "yoyo rope drop: grows while web counter <= 5"),
    (0x020C6C88, 0xE5950008, ("hook", "bl 0x02370840"), "crate throw: substate counter / F (compare with 3)"),
    (0x020C6CD4, 0xE5950008, ("hook", "bl 0x02370840"), "crate throw: substate counter / F (compare with 5)"),
    (0x020C6E4C, 0xE5950008, ("hook", "bl 0x02370820"), "crate throw: switch over the substate counter (caves/crate.s)"),
    (0x020C7524, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2, 1)), "web target search done after counter > 2, plus one original step (the zip started early)"),
    (0x020C9AE8, 0xE5951000, ("hook", "bl 0x02370400"), "ramp target / F (caves/ramp.s, CT)"),
    (0x020C9B40, 0xE5951000, ("hook", "bl 0x02370400"), "ramp target / F, second site"),
    (0x020C9B48, 0xE5943000, ("hook", "bl 0x02370410"), "ramp step / F (CA; / F^2 for T+0x174)"),
    (0x020C9BE8, 0xE1520003, ("asm", "cmp r2, r3, asr #{}", SH), "air control: compare with max air speed T+0x3C / F"),
    (0x020C9C44, 0xE1520003, ("asm", "cmp r2, r3, asr #{}", SH), "air control: same compare, twin"),
    # Every other compare of the hero state counter (+8) with a constant: cancel windows, landing
    # delays, combo and launch timings (found by listing all of them, notes/retroid_bugs_3.md).
    (0x020B5DE4, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "state counter > 4"),
    (0x020B6380, 0xE3500014, ("asm", "cmp r0, #{}", steps_incl(20)), "state counter > 20"),
    (0x020B6838, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter > 3"),
    (0x020B6A00, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B6CA8, 0xE3510005, ("asm", "cmp r1, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B740C, 0xE3510006, ("asm", "cmp r1, #{}", steps(6)), "state counter < 6"),
    (0x020B7588, 0xE3510002, ("asm", "cmp r1, #{}", steps(2)), "state counter >= 2"),
    (0x020B7788, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B7A90, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B7CE8, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "state counter > 2"),
    (0x020B7D0C, 0xE3500005, ("asm", "cmp r0, #{}", steps(5)), "state counter < 5"),
    (0x020B7F1C, 0xE3510004, ("asm", "cmp r1, #{}", steps_incl(4)), "state counter > 4"),
    (0x020B7FE4, 0xE3510005, ("asm", "cmp r1, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B8328, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B8468, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B8928, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B8AC4, 0xE3500006, ("asm", "cmp r0, #{}", steps_incl(6)), "state counter <= 6"),
    (0x020B8B48, 0xE351000A, ("asm", "cmp r1, #{}", steps_incl(10)), "state counter <= 10"),
    (0x020B8BD0, 0xE3500009, ("asm", "cmp r0, #{}", steps_incl(9)), "state counter <= 9"),
    (0x020B8CD8, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B8D0C, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B8E30, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B8E54, 0xE3500009, ("asm", "cmp r0, #{}", steps_incl(9)), "state counter <= 9"),
    (0x020B8E78, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B9160, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B9184, 0xE3500009, ("asm", "cmp r0, #{}", steps_incl(9)), "state counter <= 9"),
    (0x020B91A8, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B9438, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B945C, 0xE3500009, ("asm", "cmp r0, #{}", steps_incl(9)), "state counter <= 9"),
    (0x020B9480, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B9558, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter > 5"),
    (0x020B9644, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "state counter <= 2"),
    (0x020B98D0, 0xE3500011, ("asm", "cmp r0, #{}", steps_incl(17)), "state counter <= 17"),
    (0x020B98F4, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020B9918, 0xE3500009, ("asm", "cmp r0, #{}", steps_incl(9)), "state counter <= 9"),
    (0x020B993C, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B9990, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020B9AF8, 0xE3510002, ("asm", "cmp r1, #{}", steps(2)), "state counter >= 2"),
    (0x020B9B5C, 0xE3510007, ("asm", "cmp r1, #{}", steps(7)), "state counter >= 7"),
    (0x020B9B6C, 0xE3510005, ("asm", "cmp r1, #{}", steps(5)), "state counter >= 5"),
    (0x020BAB70, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter > 1"),
    (0x020BADD4, 0xE3500004, ("asm", "cmp r0, #{}", steps_incl(4)), "state counter <= 4"),
    (0x020BB314, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020BB848, 0xE3500006, ("asm", "cmp r0, #{}", steps_incl(6)), "state counter <= 6"),
    (0x020BB9D0, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter > 1"),
    (0x020BB9F4, 0xE3500007, ("asm", "cmp r0, #{}", steps(7)), "state counter >= 7"),
    (0x020BBAF4, 0xE350000F, ("asm", "cmp r0, #{}", steps(15)), "state counter >= 15"),
    (0x020BBBF8, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter <= 1"),
    (0x020BBF08, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter > 3"),
    (0x020BC9FC, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter > 1"),
    (0x020BCA14, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "state counter > 2"),
    (0x020BCAF8, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter > 5"),
    (0x020BCB4C, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter <= 3"),
    (0x020BD800, 0xE3500001, ("asm", "cmp r0, #{}", steps(1)), "state counter == 1"),
    (0x020BDC38, 0xE3500078, ("asm", "cmp r0, #{}", lambda F: 120 * F), "state counter <= 120"),
    (0x020BF2A0, 0xE3500004, ("asm", "cmp r0, #{}", steps(4)), "state counter == 4"),
    (0x020BF9A4, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter > 3"),
    (0x020C06FC, 0xE3510009, ("asm", "cmp r1, #{}", steps_incl(9)), "state counter > 9"),
    (0x020C0B44, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "state counter <= 2"),
    (0x020C15B4, 0xE3500005, ("asm", "cmp r0, #{}", steps_incl(5)), "state counter <= 5"),
    (0x020C2384, 0xE3500005, ("asm", "cmp r0, #{}", steps(5)), "state counter == 5"),
    (0x020C3A78, 0xE3500003, ("asm", "cmp r0, #{}", steps(3)), "state counter == 3"),
    (0x020C4274, 0xE3500003, ("asm", "cmp r0, #{}", steps_incl(3)), "state counter > 3"),
    (0x020C42EC, 0xE3500008, ("asm", "cmp r0, #{}", steps_incl(8)), "state counter <= 8"),
    (0x020C4400, 0xE352000C, ("asm", "cmp r2, #{}", steps(12)), "state counter >= 12"),
    (0x020C4DE4, 0xE3500002, ("asm", "cmp r0, #{}", steps(2)), "state counter == 2"),
    (0x020C73BC, 0xE3530004, ("asm", "cmp r3, #{}", steps(4)), "state counter >= 4"),
    (0x020C74F0, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter <= 1"),
    (0x020C76B4, 0xE3500003, ("asm", "cmp r0, #{}", steps(3)), "state counter == 3"),
    (0x020C8434, 0xE3500002, ("asm", "cmp r0, #{}", steps_incl(2)), "state counter <= 2"),
    (0x020C8498, 0xE3500003, ("asm", "cmp r0, #{}", steps(3)), "state counter == 3"),
    (0x020C99DC, 0xE3500001, ("asm", "cmp r0, #{}", steps_incl(1)), "state counter > 1"),
    (0x020CA324, 0xE3500004, ("asm", "cmp r0, #{}", steps(4)), "state counter >= 4"),
    # Readers of the physics table that need another scale than the entry.
    (0x020986B8, 0xE5900024, ("hook", "bl 0x02370AE0"), "enemy |vx| limit / F (caves/velread.s)"),
    (0x0209D9DC, 0xE5900088, ("hook", "bl 0x02370AF0"), "enemy |vx| limit / F (caves/velread.s)"),
    (0x020A3914, 0xE5900014, ("hook", "bl 0x02370B00"), "enemy |vx| limit / F (caves/velread.s)"),
    (0x020C2620, 0xE5900254, ("hook", "bl 0x02370A80"), "T+0x254 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C27B0, 0xE5900254, ("hook", "bl 0x02370A80"), "T+0x254 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C3F70, 0xE5900254, ("hook", "bl 0x02370A80"), "T+0x254 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C6D9C, 0xE5900254, ("hook", "bl 0x02370A80"), "T+0x254 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C59C8, 0xE59001F0, ("hook", "bl 0x02370A90"), "T+0x1F0 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C5A64, 0xE59001F0, ("hook", "bl 0x02370A90"), "T+0x1F0 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C4B7C, 0xE5910218, ("hook", "bl 0x02370AA0"), "T+0x218 as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020BDF80, 0xE591015C, ("hook", "bl 0x02370AB0"), "T+0x15C as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C09A8, 0xE591015C, ("hook", "bl 0x02370AB0"), "T+0x15C as a ramp target: x F, the ramp divides it (caves/velread.s)"),
    (0x020C03A8, 0xE5910268, ("hook", "bl 0x02370AC0"), "T+0x268 stored in vx: / F (caves/velread.s)"),
    (0x020C68A0, 0xE5901000, ("hook", "bl 0x02370AD0"), "minimum vx carrying a crate (T+0x80, T+0x14C): / F (caves/velread.s)"),
    (0x020C6B8C, 0xE1A02602, ("asm", "lsl r2, r2, #{}", lambda F: 12 - SH(F)), "crate wind-up: hand position from the state counter / F"),
    (0x020CE2A8, 0xE3500019, ("asm", "cmp r0, #{}", steps(25)), "web-move state machine: timer 25 steps"),
    (0x020CE6A4, 0xE2801001, ("hook", "bl 0x02370880"), "web moves: hang counter +0x88 counts one step in F/2 (caves/hang120.s)", {"only": 4}),
    (0x020CE6B0, 0xE3500064, ("asm", "cmp r0, #{}", lambda F: 200), "web moves: hang before the yoyo, 100 steps: 200 (byte counter: 400 does not fit, so at F = 4 it counts every other step)"),
    (0x020CE82C, 0xE3500019, ("asm", "cmp r0, #{}", steps(25)), "web moves: timer 25 steps"),
    (0x020CEC8C, 0xE3500014, ("asm", "cmp r0, #{}", steps(20)), "web moves: timer 20 steps"),
    (0x020CEF5C, 0xE350002D, ("asm", "cmp r0, #{}", steps(45)), "web moves: timer 45 steps"),
    (0x020CF110, 0xE3500005, ("asm", "cmp r0, #{}", steps(5)), "web moves: start of the swing, 5 steps"),
    # Static class data
    (0x020D2F74, 0xE5840018, ("hook", "bl 0x02370A20"), "global step counter: also store it at a fixed address, the original moves on a reload (caves/gcopy.s)"),
    (0x020E2934, 0xE350002D, ("asm", "cmp r0, #{}", steps_incl(45)), "death: the revive minigame starts when the counter at +0xBC (counts while health <= 0) passes 45"),
    (0x0204E2FC, 0x4280000C, ("asm", "addmi r0, r0, #{}", steps(12)), "button icon in the world (lobby X): blink period 12 steps"),
    (0x020EAAE0, 0xE92D4030, ("hook", "b 0x02370B20"), "revive minigame: full frame rate, one step in F (caves/minigame.s)"),
    (0x0212E258, 0x00000800, "speed", "web rope: shortening speed while holding UP (rope class data 0x0212E244 +0x14, 0x0205FC50)"),
    (0x0212E260, 0x00001000, "speed", "animation timeline clock step (class 0x0212E244 +0x1C)"),
    # Physics table T (0x021341F4), filled at runtime
    (T + 0x0C, 0x3000, "speed", "T+0x0C wall run start vy clamp, max"),
    (T + 0x10, 0x1000, "speed", "T+0x10 speed"),
    (T + 0x14, 0x2C00, "speed", "T+0x14 speed"),
    (T + 0x18, 0x2666, "speed", "T+0x18 wall run start vy clamp, min"),
    (T + 0x1C, 0x1800, "speed", "T+0x1C speed"),
    (T + 0x20, 0x1800, "speed", "T+0x20 wall run ends (crawl) when vy is below"),
    (T + 0x28, 0x2C00, ("value", lambda F: 11982 // F - {2: 114, 4: 28}[F]), "T+0x28 jump cut window, low edge (see T+0x34)"),
    (T + 0x2C, 0x0800, "same", "T+0x2C slippery-surface ramp multiplier (x0.5, dimensionless): unchanged"),
    # The original falls into this window (0x2C00-0x3000) in one step only: 3 steps after a jump of T+0x8C, at 14745 - 3 x 921 =
    # 11982. Is the button still held? If not, vy = T+0x74. F steps would ask F times, the first one a step too early: a
    # window one small step wide round the same speed asks once and at the same moment.
    (T + 0x34, 0x3000, ("value", lambda F: 11982 // F + {2: 115, 4: 29}[F]), "T+0x34 jump cut window, high edge"),
    (T + 0x3C, 0x1800, "same", "T+0x3C max air speed: unchanged, scaled at its readers"),
    (T + 0x4C, 0x0199, "speed", "T+0x4C air-control ramp step (CA divides by F again)"),
    (T + 0x50, 0x2000, "speed", "T+0x50 speed"),
    (T + 0x5C, 0x0199, "accel", "T+0x5C swing acceleration (added to vx every step, 0x020C0F60)"),
    (T + 0x64, 0x5000, "speed", "T+0x64 web zip speed"),
    (T + 0x68, 0x0C00, "speed", "T+0x68 speed"),
    (T + 0x74, 0x0C00, "speed", "T+0x74 wall-jump apex window value"),
    (T + 0x78, 0x2000, "speed", "T+0x78 vy of the second chained wall jump"),
    (T + 0x7C, 0x2800, "same", "T+0x7C unchanged"),
    (T + 0x8C, 0x3999, "speed", "T+0x8C wall jump vy (first jump)"),
    (T + 0x90, 0x007A, "accel",
     "T+0x90 swing acceleration without pushing (added to vx, 0x020C0F7C); 12 before caves/motion.c, against swings that grew"),
    (T + 0x94, 0x2800, "speed", "T+0x94 epic jump impulse"),
    (T + 0x98, 0x0266, "speed", "T+0x98 air-control ramp step (CA divides by F again)"),
    (T + 0x9C, 0x0333, "speed", "T+0x9C run/walk ramp step (CA divides by F again)"),
    (T + 0xBC, 0x0999, "speed", "T+0xBC speed", {"v60": 0x4CC}),
    (T + 0xD4, 0x1000, "speed", "T+0xD4 first swing impulse (x2 at 0x020C0C3C)"),
    (T + 0x110, 0x3333, "speed", "T+0x110 speed", {"v60": 0x1999}),
    (T + 0x150, 0x0666, "speed", "T+0x150 speed"),
    (T + 0x154, 0x1800, "speed", "T+0x154 speed"),
    (T + 0x158, 0x0333, "speed", "T+0x158 skid/brake ramp step (CA divides by F again)"),
    (T + 0x198, 0x2800, "speed", "T+0x198 speed"),
    (T + 0x19C, 0x0C00, "speed", "T+0x19C yoyo: hero speed needed to start the swing"),
    (T + 0x200, 0x02CC, "speed", "T+0x200 ground slide braking after a knockdown (state 75): measured, behaves as a speed (/F)"),
    (T + 0x204, 0x0199, "speed", "T+0x204 speed or ramp step"),
    (T + 0x214, 0x0199, "speed", "T+0x214 speed or ramp step"),
    (T + 0x21C, 0x3800, "speed", "T+0x21C wall jump vertical impulse"),
    (T + 0x220, 0x2B33, "speed", "T+0x220 wall jump vertical impulse"),
    (T + 0x264, 0x1E66, "speed", "T+0x264 wall jump horizontal speed"),
    (T + 0x274, 0x2800, "speed", "T+0x274 speed"),
    (T + 0x278, 0x0199, "accel", "T+0x278 wall run gravity"),
    (T + 0x290, 0xFFFFB000, "speed", "T+0x290 speed (negative)"),
    (T + 0x294, 0x3800, "speed", "T+0x294 speed"),
    (T + 0x298, 0xFFFFC800, "speed", "T+0x298 speed (negative)"),
    # Entries first missed: found by listing every reader of the table (notes/retroid_bugs_3.md).
    (T + 0x054, 0x3000, "speed", "T+0x54 vy given on the state change at 0x020BE48C"),
    (T + 0x0AC, 0x2400, "speed", "T+0xAC |vx| threshold when landing"),
    (T + 0x0C0, 0x007A, "speed", "T+0xC0 excess air speed ramp step (CA divides by F again)"),
    (T + 0x118, 0x0147, "speed", "T+0x118 air attack vx ramp step (CA divides by F again)"),
    (T + 0x11C, 0x0CCC, "accel", "T+0x11C air attack vy ramp step (vertical ramp 0x020C9B88)"),
    (T + 0x120, 0x03AE, ("value", HOVER(942)), "T+0x120 air attack: vy kept every step (HOVER)"),
    (T + 0x124, 0x2C00, "speed", "T+0x124 crate jump vy"),
    (T + 0x128, 0x1800, "speed", "T+0x128 vy, off a ceiling"),
    (T + 0x134, 0x0400, "speed", "T+0x134 slow slide vx"),
    (T + 0x148, 0x2000, "speed", "T+0x148 crate jump vy, light crate"),
    (T + 0x15C, 0x1800, "speed", "T+0x15C |vx| threshold to brake"),
    (T + 0x164, 0x1000, "speed", "T+0x164 ramp step on slippery floor (CA divides by F again)"),
    (T + 0x1D0, 0x2400, "speed", "T+0x1D0 |vx| threshold"),
    (T + 0x1E0, 0x4000, "speed", "T+0x1E0 swing exit speed, split by the rope angle"),
    (T + 0x1E4, 0x0CCC, "accel", "T+0x1E4 vy ramp step, twin of T+0x11C"),
    (T + 0x1E8, 0x03AE, ("value", HOVER(942)), "T+0x1E8 vy kept every step, twin of T+0x120 (HOVER)"),
    (T + 0x1EC, 0x0147, "speed", "T+0x1EC vx ramp step (CA divides by F again)"),
    (T + 0x1F0, 0x0400, "speed", "T+0x1F0 vx limit"),
    (T + 0x1F4, 0x1000, "speed", "T+0x1F4 vy threshold"),
    (T + 0x1F8, 0x0C00, "speed", "T+0x1F8 vx push limit"),
    (T + 0x208, 0x0266, "accel", "T+0x208 knockdown vy ramp step (vertical ramp)"),
    (T + 0x20C, 0x0266, "speed", "T+0x20C knockdown vx ramp step (CA divides by F again)"),
    (T + 0x210, 0x2000, "speed", "T+0x210 roll after a knockdown: minimum vx"),
    (T + 0x218, 0x2000, "speed", "T+0x218 roll vx"),
    (T + 0x224, 0x1800, "speed", "T+0x224 vx"),
    (T + 0x238, 0x1800, "speed", "T+0x238 vx of the dive"),
    (T + 0x23C, 0xFFFFB000, "speed", "T+0x23C dive vy"),
    (T + 0x244, 0x0C00, "speed", "T+0x244 vx clamp"),
    (T + 0x254, 0x0333, "speed", "T+0x254 air attack max vx"),
    (T + 0x25C, 0x0133, ("value", HOVER(307)), "T+0x25C air attack with a web line: vy kept every step (HOVER)"),
    (T + 0x2A0, 0x1333, "speed", "T+0x2A0 vy"),
    # Enemy physics tables E1 (0x021329B8) and E2 (0x0213366C), same layout ideas as T.
    (0x021329D8, 0x2000, "speed", "enemy E1+0x20 state 11, jumps in from the background: approach per step"),
    (0x021329E4, 0x4000, "speed", "enemy E1+0x2C state 11, jumps in from the background: first vertical speed"),
    (0x021329F0, 0x4000, "speed", "enemy E1+0x38 swing exit speed"),
    (0x021329F8, 0x1000, "speed", "enemy E1+0x40 speed after a jump, split by an angle; vy threshold"),
    (0x02132A18, 0x1000, "speed", "enemy E1+0x60 vy threshold"),
    (0x02132A30, 0x2400, "speed", "enemy E1+0x78 |vx| threshold"),
    (0x02132A58, 0x0C00, "speed", "enemy E1+0xA0 vx push limit"),
    (0x02132A6C, 0x0400, "speed", "enemy E1+0xB4 slow slide vx"),
    (0x02132A7C, 0x03AE, ("value", HOVER(942)), "enemy E1+0xC4 hit in the air: vy kept every step (HOVER)"),
    (0x02132AB8, 0xFFFFB000, "speed", "enemy E1+0x100 dive vy"),
    (0x02132AC4, 0x3800, "speed", "enemy E1+0x10C dive vx"),
    (0x02132AC8, 0xFFFFC800, "speed", "enemy E1+0x110 dive vy"),
    (0x02132AD0, 0x1333, "speed", "enemy E1+0x118 vy"),
    (0x021336AC, 0xFFFFFECD, ("value", HOVER(-307)), "enemy E2+0x40 hit in the air: vy kept every step (HOVER)"),
    (0x0213046C, 0x0800, "speed", "characters that touch: how far they are pushed apart per step, at most"),
    (0x02130474, 0x01C2, "speed", "moving floor: how far it carries per step"),
    (0x0212D144, 0x0199, "accel", "pickup gravity"),
    (0x0212D150, 0x00CC, "speed", "pickup rest speed"),
    (0x0212D158, 0x1800, "speed", "pickup launch speed"),
    (0x0212D15C, 0x019A, ("value", KEEP(410)), "pickup speed kept per step once collected"),
    (0x0212D160, 0x0E66, ("value", DRAG(3686)), "pickup drag once collected"),
    (0x0212D168, 0x0800, "speed", "pickup launch speed, random part"),
    (0x0212D174, 0x00CC, "accel", "pickup pull to the hero, far"),
    (0x0212D180, 0x0F86, ("value", KEEP(3974)), "pickup speed kept per step"),
    (0x0212D184, 0x00CC, "accel", "pickup pull to the hero, near"),
    (0x0212D18C, 0x0400, "speed", "pickup bounce threshold speed"),
    (0x0212D194, 0x007A, ("value", DRAG(122)), "pickup drag"),
    # Projectile types: rows of 0x50 bytes at 0x02138C54 (class 0x0212D8E4, update 0x020589E0)
    (0x02138CA8, 0x00030258, ("value", lambda F: 0x30000 | 600 * F), "projectile type 1: life 600 steps"),
    (0x02138CB4, 0x019A, "accel", "projectile type 1: gravity"),
    (0x02138CC8, 0x0029, ("value", DRAG(41)), "projectile type 1: drag"),
    (0x02138CCC, 0x0333, ("value", DRAG(819)), "projectile type 1: drag after the hit"),
    (0x02138CDC, 0x0400, "speed", "projectile type 1: bounce threshold speed"),
    (0x02138CF8, 0x0000005A, ("value", lambda F: 90 * F), "projectile type 2: life 90 steps"),
    (0x02138D04, 0x019A, "accel", "projectile type 2: gravity"),
    (0x02138D18, 0x0029, ("value", DRAG(41)), "projectile type 2: drag"),
    (0x02138D1C, 0x0333, ("value", DRAG(819)), "projectile type 2: drag after the hit"),
    (0x02138D2C, 0x04CD, "speed", "projectile type 2: bounce threshold speed"),
    (0x02138D48, 0x0000012C, ("value", lambda F: 300 * F), "projectile type 3: life 300 steps"),
    (0x02138D64, 0x2000, "speed", "projectile type 3: speed"),
    (0x02138D6C, 0x04CD, ("value", DRAG(1229)), "projectile type 3: drag after the hit"),
    (0x02138D98, 0x0000012C, ("value", lambda F: 300 * F), "projectile type 4: life 300 steps"),
    (0x02138DB4, 0x2000, "speed", "projectile type 4: speed"),
    (0x02138DBC, 0x04CD, ("value", DRAG(1229)), "projectile type 4: drag after the hit"),
    (0x02138DE8, 0x0000012C, ("value", lambda F: 300 * F), "projectile type 5: life 300 steps"),
    (0x02138E04, 0x2000, "speed", "projectile type 5: speed"),
    (0x02138E0C, 0x04CD, ("value", DRAG(1229)), "projectile type 5: drag after the hit"),
    (0x02138E38, 0x0000003C, ("value", lambda F: 60 * F), "projectile type 6: life 60 steps"),
    (0x02138E48, 0x0005038E, ("value", lambda F: round(910 / F) | (5 * F - F // 2) << 16), "projectile type 6: turn rate, homing from step 5 (half a step before: the original turns, then moves)"),
    (0x02138E4C, 0x00000014, ("value", lambda F: 19 * F + 1 - F // 2), "projectile type 6: homing until step 20"),
    # each step (v + thrust) x 0.8: the thrust that keeps the same 2 pixels a step with the drag of a small step (0x0800 / F^2 flew 9 % faster)
    (0x02138E50, 0x0800, ("value", lambda F: round(0x2000 * (0.8 ** (-1 / F) - 1) / F)), "projectile type 6: thrust"),
    (0x02138E54, 0x2000, "speed", "projectile type 6: speed"),
    (0x02138E58, 0x0333, ("value", DRAG(819)), "projectile type 6: drag"),
    (0x02138E5C, 0x0C00, ("value", DRAG(3072)), "projectile type 6: drag after the hit"),
    (0x02138E88, 0x0000012C, ("value", lambda F: 300 * F), "projectile type 7: life 300 steps"),
    (0x02138E94, 0x019A, "accel", "projectile type 7: gravity"),
    (0x02138EA8, 0x0029, ("value", DRAG(41)), "projectile type 7: drag"),
    (0x02138EAC, 0x0800, ("value", DRAG(2048)), "projectile type 7: drag after the hit"),
    (0x02138EFC, 0x04CD, ("value", DRAG(1229)), "projectile type 8: drag after the hit"),
    (0x02138F4C, 0x04CD, ("value", DRAG(1229)), "projectile type 9: drag after the hit"),
    (0x0212D7EC, 0x071C0100, ("value", lambda F: round(1820 / F) << 16 | 0x100), "projectile random spin (high half)"),
    (0x0212D7F8, 0x2000, "speed", "projectile knocked back: max vx"),
    (0x0212D7FC, 0x2000, "speed", "projectile knocked back: max vy"),
    (0x0212D800, 0x0CCC, "speed", "projectile knocked back: min vy"),
    (0x0212D804, 0x1000, "speed", "projectile knocked back: min vx"),
    (0x0212D828, 0x1000, "speed", "projectile knocked back: vx factor"),
    (0x0212D82C, 0x0C00, "speed", "projectile knocked back: vy factor"),
    # Thrown props parameter row 0x02139798 (crates)
    (0x021397BC, 0x039A, "accel", "thrown prop gravity (row+0x24)", {"v60": 0xE6}),
    (0x021397C4, 0x007B, "accel", "thrown prop drag (row+0x2C)"),
    (0x0213CA94, 0x0333, "speed", "skid/brake related ramp step"),
]

# ---------------------------------------------------------------- pictures on the way (F = 4 only)
# Title, menus, pause, comics and the lower screen: caves/screen.c and its stubs caves/screenhooks.s, one block.
# Place: the start-up functions (static initialisers, 0x02110354-0x021193B3), which run once at power-on. So the block
# is written only after the last of them ran: it is the one that puts a 4 in 0x0213D87C (0 until then, 4 for good).
# (The heap the SDK gives the ARM7, 0x023F91BC-0x023FF000, is free too, but code cannot run there.)
SCREEN, SCREEN_DATA, SCREEN_END = 0x02112000, 0x02113800, 0x02116000
# Falling and the web swing at every F: caves/motion.c, in the same place (see there)
MOTION, MOTION_DATA, MOTION_END = 0x02116000, 0x02116C00, 0x02117000
MOTION_SITES = [
    (0x020708E4, 0xEB00005C, "bl {fall}", "gravity: way fallen inside a step"),
    (0x02070928, 0xEB001CF0, "bl {fall_speed}", "gravity: speed left after the move"),
    (0x02070960, 0xE5990264, "bl {side_way}", "run-up: way moved sideways"),
    (0x020C11AC, 0xE1A040C2, "bl {rope_dist}", "web swing: distance to the anchor"),
    (0x020C1284, 0xE5801018, "bl {rope_fix}", "web swing: speed on the rope"),
    (0x020132E8, 0xEB000005, "bl {anim_step}", "animations: one small step"),
    (0x02013F94, 0xEBFFFCDA, "bl {anim_set}", "animations: put at a frame"),
    (0x020131A4, 0xE584000C, "bl {anim_clear}", "animations: a new one starts"),
    (0x0201404C, 0xE12FFF32, "bl {anim_pos}", "animations: where is it?"),
    (0x020135F4, 0xE12FFF32, "bl {anim_pos}", "animations: has it ended?"),
    (0x02014094, 0xE59020FC, "b {anim_rounds}", "animations: how many rounds?"),
    (0x0207FF40, 0xEB000DF4, "bl {combo}", "combo meter and its pop-ups: one step in F"),
    (0x0209F924, 0xE59710B0, "bl {calm}", "enemy: +0xB0 fades one step in F"),
    (0x020A87BC, 0xE2421001, "b {leaf_wait}", "enemy: wait +0x9C, one step in F"),
    (0x020BDAA0, 0xE2801001, "bl {idle_up}", "hero: idle time +0x92"),
    (0x020BDB38, 0xE2801001, "bl {idle_up}", "hero: idle time +0x92"),
    (0x0205A3EC, 0xC2411001, "blgt {count_r1}", "object in the world: wait +0x1A4"),
    (0x020B4344, 0xC2400001, "blgt {still}", "hero: wait +0x91, stands still 3 to 7 steps after some moves"),
    (0x0204BA7C, 0xE5990084, "bl {far_wait}", "enemy off the screen: wait before it is removed (+0x84), one step in F"),
    (0x0209BFF8, 0xE5910020, "bl {crawl_01}", "enemy on a wall or ceiling: speed of its type, vx"),
    (0x0209C56C, 0xE5910020, "bl {crawl_01}", "enemy on a wall or ceiling: speed of its type, vx"),
    (0x0209C3B4, 0xE5902020, "bl {crawl_20}", "enemy on a wall or ceiling: speed of its type, vx"),
    (0x0209C43C, 0xE5902020, "bl {crawl_20}", "enemy on a wall or ceiling: speed of its type, vx"),
    (0x0209CB40, 0xE5902020, "bl {crawl_20}", "enemy on a wall or ceiling: speed of its type, vy"),
    (0x0209CBA4, 0xE5902020, "bl {crawl_20}", "enemy on a wall or ceiling: speed of its type, vy"),
    (0x0209CC4C, 0xE5902020, "bl {crawl_20}", "enemy on a wall or ceiling: speed of its type, vy"),
    (0x020967C0, 0xE5912020, "bl {crawl_21}", "enemy on a wall or ceiling: speed of its type, threshold of vy"),
    (0x02098334, 0xE591001C, "bl {run_01}", "enemy jump: vx, run speed of its type"),
    (0x0209610C, 0xE591101C, "bl {run_11}", "enemy run: |vx| that lets it end in a slide"),
    (0x0208E004, 0xE591101C, "bl {run_11}", "enemy AI: attack out of a run only at full speed"),
    (0x020AF010, 0xE591101C, "bl {run_11}", "big enemy AI: attack out of a run only at full speed"),
    (0x0208FCA4, 0xE5901024, "bl {leap_10}", "enemy AI: time a jump takes to reach the hero, in steps"),
    (0x02073C44, 0xEBFE80F9, "bl {anim_whole}", "animations: where was it? (frame events)"),
    (0x02073C84, 0xEBFE80E9, "bl {anim_whole}", "animations: where is it now? (frame events)"),
    (0x02073D18, 0xE59D1108, "bl {drawn_to}", "animations: the move drawn into one, up to"),
    (0x02073D2C, 0xE5903000, "bl {drawn_from}", "animations: the move drawn into one, from"),
    (0x020752FC, 0xEBFFF22A, "bl {drawn_speed}", "animations: speed left by the move drawn into one"),
    (0x02130690, 0x0207C6C8, "{cam}", "camera: its four springs, once per original step (vtable)"),
]
SCREEN_GUARD = (0x5213D87C, 0x00000004, "only once the start-up functions have run")
SCREEN_FILES = ["screenhooks.s", "screen.c"]
SCREEN_SITES = [  # (address, original word, what goes there, what)
    (0x020067BC, 0xE3500002, "bl {first_look}", "wait of the main loop: first look at the VBlank count"),
    (0x020067CC, 0xE3500002, "bl {next_look}", "wait of the main loop: after each other VBlank"),
    (0x0200501C, 0xE92D4008, "b {bright_set}", "brightness of a screen: set"),
    (0x02005054, 0xE92D4008, "b {bright_get}", "brightness of a screen: read (the game's value, not the register's)"),
    (0x020051DC, 0xE92D4070, "b {bright_step}", "fades: one step"),
    (0x0200463C, 0xE92D000F, "b {glow}", "palettes that glow: next colours"),
    (0x020D2CE4, 0xEB00053B, "bl {lower}", "lower screen in play: one step in 4 loops"),
    (0x0201BFF0, 0x0201BFF4, "{plane_draw}", "comics: draw a plane"),
    (0x0201C1D4, 0xEB037917, "bl {plane_view}", "comics: part of a pixel of the plane"),
    (0x0201C330, 0xEBFFFC30, "bl {tile_find}", "comics: where a tile is, also just after it left"),
    (0x0201AD94, 0xEBFFE696, "bl {tile_upload_site}", "comics: new tiles wait for their place"),
]


def c_block(F, files, base, data, end, sites, name):
    """A C block and its sites: [(address, word, what)]. Needs a clang that knows ARM (Apple's does)."""
    def run(*a):
        r = subprocess.run(a, capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr)
        return r.stdout
    gnu = "/opt/homebrew/bin/arm-none-eabi-"
    with tempfile.TemporaryDirectory() as t:
        objs = []
        for f in files:
            objs.append(f"{t}/{f}.o")
            src = os.path.join(CAVES, f)
            if f.endswith(".s"):
                run(gnu + "as", "-mcpu=arm946e-s", "--defsym", f"F={F}", "--defsym", f"SH={int(math.log2(F))}", "--defsym", f"GCOPY={G}", src, "-o", objs[-1])
            else:
                run("clang", "--target=armv5te-none-eabi", "-mcpu=arm946e-s", "-Os", "-ffreestanding", "-fomit-frame-pointer",
                    "-fno-builtin", "-fno-unroll-loops", "-fno-vectorize", "-fno-jump-tables", "-Wall", f"-DF={F}", "-c", src, "-o", objs[-1])
        with open(f"{t}/ld", "w") as f:
            f.write("SECTIONS { . = %#x; .text : { *(.text .text.* .rodata .rodata.*) CODEEND = .; } . = %#x; "
                    ".bss (NOLOAD) : { *(.bss) DATAEND = .; } /DISCARD/ : { *(.ARM*) *(.comment) *(.note*) } }" % (base, data))
        run(gnu + "ld", "-T", f"{t}/ld", "-o", f"{t}/a.elf", *objs)
        run(gnu + "objcopy", "-O", "binary", "-j", ".text", f"{t}/a.elf", f"{t}/a.bin")
        names = {q[2]: int(q[0], 16) for q in (l.split() for l in run(gnu + "nm", f"{t}/a.elf").splitlines())
                 if len(q) == 3 and q[2][0] != "$"}
        b = open(f"{t}/a.bin", "rb").read()
    if names["CODEEND"] > data or names["DATAEND"] > end:
        raise SystemExit(f"{name} does not fit")
    out = [(base + i, int.from_bytes(b[i:i + 4], "little"), f"cave {name}") for i in range(0, len(b), 4)]
    for addr, _, new, what in sites:
        if new[0] == "{":
            word = names[new[1:-1]]
        else:
            (_, word), = assemble(addr, new.format(**{k: hex(v) for k, v in names.items()}))
        out.append((addr, word, f"{what} (caves/{name})"))
    return out


def start_up_blocks(F):
    """The C blocks in the start-up functions' place, under their condition. At F = 2 the condition is asked again every
    15 lines or less, because the 60 fps code is delivered in parts of 18 lines."""
    close = (0xD2000000, 0, "end of the condition")
    words = c_block(F, ["motionhooks.s", "motion.c"], MOTION, MOTION_DATA, MOTION_END, MOTION_SITES, "motion.c")
    if F == 4:
        words += c_block(F, SCREEN_FILES, SCREEN, SCREEN_DATA, SCREEN_END, SCREEN_SITES, "screen.c")
        return [SCREEN_GUARD] + words + [close]
    out = []
    for i in range(0, len(words), 14):
        out += [SCREEN_GUARD] + words[i:i + 14] + [close]
    return out


def round_half_up(x):
    return math.floor(x + 0.5)


def s32(v):
    return v - (1 << 32) if v & 0x80000000 else v


def build(F):
    codes, rounded = [], []
    for base, name, fs in CAVE_FILES:
        if F in fs:
            codes += cave(base, name, F)
    for entry in PATCHES:
        addr, orig, kind, what = entry[:4]
        opt = entry[4] if len(entry) > 4 else {}
        if opt.get("only", F) != F:
            continue
        v60 = {2: opt["v60"]} if "v60" in opt else {}
        if kind in ("speed", "accel"):
            d = F if kind == "speed" else F * F
            exact = s32(orig) / d
            v = v60.get(F, round_half_up(exact))
            if v != exact:
                rounded.append(f"{addr:08X} {what}: {s32(orig)}/{d} = {exact:g} -> {v}")
            value = v & 0xFFFFFFFF
        elif kind == "same":
            value = orig
        elif kind[0] == "value":
            value = kind[1](F)
            rounded.append(f"{addr:08X} {what}: -> {value}")
        elif kind[0] == "hook":
            (_, value), = assemble(addr, kind[1])
        elif kind[0] == "asm":
            (_, value), = assemble(addr, kind[1].format(kind[2](F)))
            if "mvn" in kind[1]:
                exact = 921 / F**2
                if exact != round_half_up(exact):
                    rounded.append(f"{addr:08X} {what}: -921/{F*F} = {-exact:g} -> {-round_half_up(exact)}")
        codes.append((addr, value, what))
    codes.sort(key=lambda c: c[0])
    codes += start_up_blocks(F)
    plain = [a for a, _, _ in codes if a >> 28 == 0]
    assert len(set(plain)) == len(plain), "two codes write the same address"
    return codes, rounded


HEADER = {
    2: ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
        "# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>",
        "# Generated by notes/build_codes.py 2 from caves/*.s and its patch list: edit those, then rebuild.",
        "# 60 fps: speeds / 2, accelerations / 4, step counters x 2. Sorted by address (the delivered order)."],
    4: ["# Action Replay codes for this game: \"ADDRESS VALUE\" in hex, one per line.",
        "# Single source of truth: the XML is built from here with  tools/codes.py xml games/<game>",
        "# Generated by games/wos/notes/build_codes.py 4 from games/wos/caves/*.s and its patch list:",
        "# edit those, then rebuild. 120 fps in WideMelon 120: speeds / 4, accelerations / 16, step",
        "# counters x 4. The limiter cave asks WideMelon 120 for 120 Hz in gameplay (register 0x04FFFA80)."],
}


def render(F, codes):
    return "\n".join(HEADER[F] + [""] + [f"{a:08X} {v:08X}   # {w}" for a, v, w in codes]) + "\n"


def code_lines(path):
    out = []
    for raw in open(path):
        line = raw.split("#", 1)[0].strip()
        if line:
            out.append(line.upper())
    return out


def main():
    F = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    if F not in (2, 4):
        raise SystemExit("factor must be 2 or 4")
    out = os.path.join(ROOT, "games", "wos" if F == 2 else "wos120", "codes.txt")
    codes, rounded = build(F)
    text = render(F, codes)
    new = [f"{a:08X} {v:08X}" for a, v, _ in codes]
    if "--check" in sys.argv:
        old = code_lines(out)
        same = old == new
        print(f"factor {F}: {len(new)} codes, {'IDENTICAL to' if same else 'DIFFERENT from'} {os.path.relpath(out, ROOT)}")
        if not same:
            import difflib
            for l in difflib.unified_diff(old, new, "current", "built", lineterm="", n=0):
                print(l)
            raise SystemExit(1)
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(text)
    print(f"factor {F}: {len(new)} codes -> {os.path.relpath(out, ROOT)}")
    if rounded:
        print("not exact:")
        for r in rounded:
            print("  " + r)


if __name__ == "__main__":
    main()
