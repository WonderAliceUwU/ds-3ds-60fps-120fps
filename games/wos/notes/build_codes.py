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
import sys

ROOT = os.path.abspath(__file__ + "/../../../..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from asm import assemble  # noqa: E402

GAME = os.path.join(ROOT, "games", "wos")
CAVES = os.path.join(GAME, "caves")
T = 0x021341F4  # physics constant table (filled at runtime: the codes rewrite it every frame)
G = 0x02296248  # global step counter

# ---------------------------------------------------------------- caves
# (base address, file, factors it is built for)
CAVE_FILES = [
    (0x02370400, "ramp.s", (2, 4)),
    (0x02370440, "knockback.s", (2, 4)),
    (0x02370500, "timers.s", (2, 4)),
    (0x02370600, "chase.s", (2, 4)),
    (0x02370640, "minigame.s", (2,)),  # unused, kept only so the 60 fps codes stay as delivered
    (0x02370880, "hang120.s", (4,)),
    (0x023708A0, "enemymove.s", (2, 4)),
    (0x023706A0, "air.s", (2, 4)),
    (0x023706AC, "limiter.s", (2, 4)),
    (0x02370740, "backjump.s", (2, 4)),
    (0x02370760, "camera.s", (2, 4)),
    (0x023707B0, "enemy.s", (2, 4)),
    (0x02370800, "crate.s", (2, 4)),
    (0x02370860, "lerp.s", (2, 4)),
    (0x023709E0, "smtimers.s", (2, 4)),
]


def cave(base, name, F):
    """Assembled words of a cave file. Zero words are left out: they are padding (`.org`) in the
    cave area, which is zero already (no cave has a zero instruction or literal)."""
    src = f".equ F, {F}\n.equ SH, {int(math.log2(F))}\n.equ FRIC, {int(4096 * 2 ** (-1 / F))}\n" + open(os.path.join(CAVES, name)).read()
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

PATCHES = [
    # Limiter (caves/limiter.s)
    (0x020067BC, 0xE3500002, ("hook", "bl 0x023706C0"), "limiter: cmp r0,#2 -> gate (1 VBlank in gameplay, 2 when G stalls)"),
    (0x020067CC, 0xE3500002, ("hook", "bl 0x023706AC"), "limiter: second cmp r0,#2 -> gate threshold"),
    # Per-step time delta used by animations (64-bit value >> 12 becomes >> (12 + log2 F))
    (0x02013010, 0xE1A01623, ("asm", "lsr r1, r3, #{}", lambda F: 12 + SH(F)), "animation time delta / F (low word)"),
    (0x02013014, 0xE1811A02, ("asm", "orr r1, r1, r2, lsl #{}", lambda F: 20 - SH(F)), "animation time delta / F (high word)"),
    (0x0201304C, 0xE1A01623, ("asm", "lsr r1, r3, #{}", lambda F: 12 + SH(F)), "animation time delta / F, twin (low word)"),
    (0x02013050, 0xE1811A02, ("asm", "orr r1, r1, r2, lsl #{}", lambda F: 20 - SH(F)), "animation time delta / F, twin (high word)"),
    # Timers
    (0x0205E308, 0xE2500001, ("hook", "b 0x02370500"), "countdown timer: subs r0,r0,#1 -> count one step in F (caves/timers.s)"),
    (0x0206E5C0, 0xE3A0000A, ("asm", "mov r0, #{}", steps(10)), "crate pickup: interpolation countdown crate+0x20C, 10 steps x F"),
    (0x0206F14C, 0xE3A01905, ("asm", "mov r1, #0x{:X}", lambda F: 0x14000 * F), "crate pickup: interpolation divisor D (0x200 case) x F"),
    (0x0206F16C, 0xE3A01A0A, ("asm", "mov r1, #0x{:X}", lambda F: 0xA000 * F), "crate pickup: interpolation divisor D x F"),
    (0x0206FCEC, 0xE5960108, ("hook", "bl 0x02370800"), "crate launch velocity / F (caves/crate.s)"),
    (0x02070A40, 0x00000399, "accel", "gravity literal 921 (not the hero's)"),
    (0x02070A6C, 0xE1A05001, ("hook", "bl 0x02370600"), "enemy chase speed / F (caves/chase.s)"),
    (0x0207325C, 0xE1DD16D8, ("hook", "bl 0x02370860"), "smooth-move routine 0x02073098: n steps x F (caves/lerp.s)"),
    (0x02073278, 0xE1DD06D8, ("hook", "bl 0x02370870"), "smooth-move routine 0x02073098: n steps x F, twin"),
    (0x020742C4, 0xE5900000, ("hook", "bl 0x02370990"), "ground friction vx / 2 per step -> vx * 2^(-1/F) (caves/enemymove.s)"),
    (0x02075A8C, 0xE2400001, ("hook", "bl 0x023707C0"), "camera track node duration: count one step in F (caves/enemy.s)"),
    (0x0207D534, 0xE5920000, ("hook", "bl 0x02370780"), "camera controller accel A / F^2 (caves/camera.s)"),
    (0x0207D544, 0xE59700A0, ("hook", "bl 0x02370760"), "camera controller gain B / F"),
    (0x0207D5D4, 0xEB01F499, ("hook", "bl 0x020FA840"), "camera spring FX_Div call, original (an older cave there was undone)"),
    (0x0207D5FC, 0xE0921001, ("hook", "bl 0x02370770"), "camera spring product / F^2"),
    (0x0208BADC, 0xC2400001, ("hook", "b 0x02370540"), "enemy wait between attacks obj+0x80: count one step in F (caves/timers.s)"),
    (0x02090B30, 0xC2400001, ("hook", "blgt 0x023707C0"), "enemy AI countdown brain+0x7C: count one step in F"),
    (0x0209201C, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy AI countdown brain+0x7C, second site"),
    (0x02092134, 0xE2400001, ("hook", "bl 0x023707C0"), "enemy AI countdown brain+0x7C, third site"),
    (0x02093BBC, 0x00000399, "accel", "gravity literal 921"),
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
    (0x020CE2A8, 0xE3500019, ("asm", "cmp r0, #{}", steps(25)), "web-move state machine: timer 25 steps"),
    (0x020CE6A4, 0xE2801001, ("hook", "bl 0x02370880"), "web moves: hang counter +0x88 counts one step in F/2 (caves/hang120.s)", {"only": 4}),
    (0x020CE6B0, 0xE3500064, ("asm", "cmp r0, #{}", lambda F: 200), "web moves: hang before the yoyo, 100 steps: 200 (byte counter: 400 does not fit, so at F = 4 it counts every other step)"),
    (0x020CE82C, 0xE3500019, ("asm", "cmp r0, #{}", steps(25)), "web moves: timer 25 steps"),
    (0x020CEC8C, 0xE3500014, ("asm", "cmp r0, #{}", steps(20)), "web moves: timer 20 steps"),
    (0x020CEF5C, 0xE350002D, ("asm", "cmp r0, #{}", steps(45)), "web moves: timer 45 steps"),
    (0x020CF110, 0xE3500005, ("asm", "cmp r0, #{}", steps(5)), "web moves: start of the swing, 5 steps"),
    # Static class data
    (0x020E2934, 0xE350002D, ("asm", "cmp r0, #{}", steps_incl(45)), "death: the revive minigame starts when the counter at +0xBC (counts while health <= 0) passes 45"),
    (0x0212E258, 0x00000800, "speed", "web rope: shortening speed while holding UP (rope class data 0x0212E244 +0x14, 0x0205FC50)"),
    (0x0212E260, 0x00001000, "speed", "animation timeline clock step (class 0x0212E244 +0x1C)"),
    # Physics table T (0x021341F4), filled at runtime
    (T + 0x0C, 0x3000, "speed", "T+0x0C wall run start vy clamp, max"),
    (T + 0x10, 0x1000, "speed", "T+0x10 speed"),
    (T + 0x14, 0x2C00, "speed", "T+0x14 speed"),
    (T + 0x18, 0x2666, "speed", "T+0x18 wall run start vy clamp, min"),
    (T + 0x1C, 0x1800, "speed", "T+0x1C speed"),
    (T + 0x20, 0x1800, "speed", "T+0x20 wall run ends (crawl) when vy is below"),
    (T + 0x28, 0x2C00, "speed", "T+0x28 wall-jump apex window, low edge"),
    (T + 0x2C, 0x0800, "same", "T+0x2C slippery-surface ramp multiplier (x0.5, dimensionless): unchanged"),
    (T + 0x34, 0x3000, "speed", "T+0x34 wall-jump apex window, high edge"),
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
    (T + 0x90, 0x007A, ("value", lambda F: {2: 12, 4: 3}[F]),
     "T+0x90 swing acceleration (added to vx, 0x020C0F7C): the 60 fps patch has 12, not 122/4; 120 keeps its real-time value 12*4/16"),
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
    # Thrown props parameter row 0x02139798 (crates)
    (0x021397BC, 0x039A, "accel", "thrown prop gravity (row+0x24)", {"v60": 0xE6}),
    (0x021397C4, 0x007B, "accel", "thrown prop drag (row+0x2C)"),
    (0x0213CA94, 0x0333, "speed", "skid/brake related ramp step"),
]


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
    assert len({a for a, _, _ in codes}) == len(codes), "two codes write the same address"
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
