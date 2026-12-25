"""IE 1-2-3 60 fps patch: hooks, caves and word patches (single source for the bench and the mod).

Design (gated limiter, like WoS):
- code.bin frame 0x14FF30 waits a second VBlank at 0x14FF74 (that is the 30 fps). The hook skips that
  wait while FLAG > 0 and decrements FLAG; FLAG is set to 2 by every update of a system that has
  been made right for 60 (the IE1 field and IE1 live match play). Anything else (menus, duels,
  special-move cutscenes, other games) keeps the original 30 fps, because FLAG runs out after 2 frames.
- ina_main1 main loop: `delta <= 1 -> pretend 2` (0xC18BE4 bhi -> b) so delta can be 1. Systems
  that scale by delta (3D anim players) are right at either rate. While gated at 30, delta is 2.
- IE1 field: per-update "steps" 2 -> 1 (the cave also sets FLAG), walking cap halved.
- IE1 special-move 3D cutscenes (Event3D screen, REWRITES["EVENT3D"]): real 60 Hz logic. Its systems
  step by the delta; the gate opens only while the special move's anim is bound and playing, and the
  match clock ticks every other update (FLAG alternates 2/3 for the parity).
- IE1 match (MATCH60, default on): NOT rescaled. The match logic keeps running once per 2 VBlanks,
  exactly as the original (AI, RNG, clock, duels, touch), and the passes in between only render, with
  the ball, players and camera shown at the midpoint of the last two logic updates (LOGIC, PASS).

Caves live in code.bin's text padding 0x258FB0-0x259000 (0x50 bytes, full: GATE/FIELD/EVENT3D) and, for
hooks in ina_main1, in blocks freed inside ina_main1 by packing a function in place (notes/compact.py drops
the port's leftover nops; ~1000 blocks, the biggest 0xB8 bytes, so keep caves small). POOL (dead code.bin
functions, 0x23116C-0x235B1C) is NOT used: caves there black-screened the Retroid at cold boot (session 5).
FLAG lives in the unused tail of the last bss page (bss ends 0x42F59C).

    from patch60 import apply; apply(emu)          # bench, right after load_state
    .venv/bin/python games3ds/ie123/notes/patch60.py   # list words
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hook import assemble, branch, split  # noqa: E402

PAD, PAD_END = 0x258FB0, 0x259000
POOL, POOL_END = 0x23116C, 0x235B1C   # proven dead code.bin functions (see docstring); 0x231154-0x23116B is the
                                      # literal pool of the live function before it (session 4 boot crash)
FLAG = 0x42F5A0
ACC = 0x42F5A4                 # match: VBlanks accumulated since the last match logic update
SKIP = ACC + 4                 # match: 1 when this update skipped the logic
NEXT = ACC + 8                 # match: 1 when the next pass will skip the logic (do not read input in it)
SAVE = 0x42FA10                # match: true values of the newest replay entry and camera while they show a midpoint
S_BALL, S_PL, S_CAM, S_PCAM = 0x08, 0x1C, 0x17C, 0x184   # SAVE layout: +0 ball entry (0 = nothing shown), +4 player
                               # entries, ball x/y/h/h2/spin, 22 x (x/y/h/facing), camera, camera before the logic (0x18C)
CAM = 0x08609BA8               # IE1 match camera: x, y in screen pixels (world fx32 >> 12 minus camera = screen)
MGR = 0x0862210C               # IE1 match manager (fixed heap address)
DELTA = 0x08609B80             # ina_main1 engine delta: VBlanks since the last main-loop update
MATCH60 = os.environ.get("IE_MATCH60", "0") == "1"   # dropped midpoint mode (session 4), kept for reference
LIVE60 = os.environ.get("IE_LIVE60", "1") == "1"     # IE1 live match play with real 60 Hz logic (session 6)
WAIT_VSYNC = 0x1BF950          # nngxWaitVSync
M1 = (0x00A89000, 0x00C4D000)  # ina_main1.cro as mapped (CRO addresses are fixed: always here)

# name: (hook address, original word, "bl"/"blgt"/..., cave source)
# GATE, FIELD and EVENT3D share one cave (and one literal) to fit in PAD: see ENTRIES and REWRITES.
HOOKS = {
    # frame: second VSync wait only when no 60 fps system updated in the last 2 frames
    "GATE": (0x14FF74, 0xEB01BE75, "bl", f"""
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        subs r1, r1, #1
        strge r1, [ip]
        bxge lr
        b 0x{WAIT_VSYNC:X}
    field:                              @ cave + 0x18: FIELD
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        mov r0, #1
        bx lr
    event3d:                            @ cave + 0x2C: EVENT3D (r1 = speed of the camera anim, 0 = none plays)
        cmp r1, #0
        bxeq lr                         @ not playing yet: stay at 30, Z set = tick the clock
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        ands r0, r1, #1                 @ Z clear: skip the clock tick on this update
        add r2, r0, #2
        str r2, [ip]
        bx lr
        .ltorg"""),
}
# extra entries into a cave: name: (hook address, original word, how, cave, byte offset in the cave)
ENTRIES = {
    # IE1 field update 0xAD90E4: [field+0x1888] = delta > 0 ? 2 : 0 -> 1, and mark "60 fps scene"
    "FIELD": (0xAD90FC, 0xC3A00002, "blgt", "GATE", 0x18),
}

# In-place rewrites of CRO code: name: (start address, original words, source assembled at start).
# The source may use {CAVE_<name>} for a cave entry (GATE start + offset).
REWRITES = {
    # IE1 match special-move 3D cutscenes: update method 0xB8E0A4 of iz1_CMainPlayScreenEvent3D (vtable
    # 0xC33E80, slot +0x1C). Its anim/camera/effect managers step by the engine delta, so the cutscene
    # plays at the original speed with delta 1. Its tail (0xB8E160-0xB8E1A8, with 2 nops) is rewritten
    # in place: after the replay check, the cave EVENT3D (GATE + 0x2C) gets the speed of the cutscene camera's anim
    # ([0x86099A0]: +0x1E4, 0 once +0x1EC = segment ended), as IE2's CAM3D: scenes with a camera and no character
    # anim (the ball going in, the stadium flight) are at 60 too. (Until 2026-12-22: anim entry 0's speed.) Only then: FLAG alternates 2/3 (the gate takes 1
    # off per frame, so the value seen next update gives the parity) and the match clock tick 0xB37C80
    # (once per update) runs on every other update, so it ticks once per 2 VBlanks like the original.
    # Loading (anim entry states 1/2, then the anim resource itself, ~25 + ~12 updates) stays at 30: the
    # loader advances once per main-loop pass, so at 60 it would finish in half the VBlanks. The tail call to 0xB37C80 becomes bl + the
    # unchanged epilogue at 0xB8E1AC (same return value).
    "EVENT3D": (0xB8E158, [0xE320F000, 0xEBFE934B, 0xE59F0068, 0xE320F000, 0xEBFF773A, 0xE3500000,
                           0xE320F000, 0x1A00000C, 0xE59F0038, 0xEBFD9801, 0xE2401A01, 0xE2511011,
                           0x1A000003, 0xE8BD4070, 0xE3A01001, 0xE59F0034, 0xEAFEA6B8, 0xE8BD4070,
                           0xE3A01000, 0xE59F0024, 0xEAFEA6B4], """
        bl 0xB32E90                     @ moved up over the nop at 0xB8E158 (r0 = [0x086099A0] already)
        ldr r0, [pc, #0x6C]             @ =0x0862210C (match manager, literal at 0xB8E1D0)
        bl 0xB6BE58                     @ replay running?
        cmp r0, #0
        bne 0xB8E1AC
        ldr r1, [r4]                    @ r4 = 0x086099A0: cutscene camera manager (made at boot, never 0)
        ldrb r2, [r1, #0x1EC]           @ its anim player (+0x1AC): this segment has ended
        cmp r2, #0
        ldreq r1, [r1, #0x1E4]          @ its speed, not 0 while a camera animation plays
        movne r1, #0
        nop
        bl {CAVE_EVENT3D}
        bne 0xB8E1AC                    @ skip the clock tick on this update
        ldr r0, [pc, #0x24]             @ =0x08615F64 (literal at 0xB8E1B8)
        bl 0xAF4188
        sub r1, r0, #0x1000
        subs r1, r1, #0x11
        moveq r1, #1
        movne r1, #0
        ldr r0, [pc, #0x24]             @ =0x0862210C (literal at 0xB8E1D0)
        bl 0xB37C80                     @ match clock tick, then the original epilogue at 0xB8E1AC"""),
}
CAVE_OFFSETS = {"EVENT3D": ("GATE", 0x2C)}

# 120 Hz display (azahar-rf `refresh = 2`): VSync divider, "step 0" of GAME.md "120 Hz". code.bin's two GSP VBlank
# handlers (top 0x10EE24, bottom 0x10EE68) bump the VSync counters [0x2B39A8+0x154/0x158] that every
# nngxWaitVSync / nngxGetVSyncCount (and so the engine delta, the GATE, FADE60/VM30 parity) is built on. Both
# are rewritten in place as one routine: it reads the system tick and, when the previous VBlank of that screen was
# less than 0.76 of a 60 Hz frame ago (the display runs at 120), it hides every other VBlank from the game
# (no counter bump, no user callback). At 60 Hz nothing changes (only the modulo-0x7FFFFFFF wrap is gone). So the
# whole game sees 60 VBlanks/s on a 120 Hz display: the current mod runs at its normal speed, each image shown twice.
# State: DIV (last tick, parity) per screen, in the unused bss tail. `IE_HZ120=1` puts it in.
HZ120 = os.environ.get("IE_HZ120", "0") == "1"   # off in the shipped 60 fps build until tested on the Retroid
DIV = 0x42FF80
FINE = DIV + 0x10              # per screen (top +0x10, bottom +0x18): VBlanks left in "fine" mode (a scene made right
                               # for 120 Hz sets both to 4 on each update; while > 0 no VBlank is hidden)
DIV_SRC = f"""
        mov r2, #0                      @ top screen handler (0x10EE24)
    common:
        push {{{{r4, r5, r6, lr}}}}
        ldr r4, lit_gsp
        ldr r5, lit_div
        add r5, r5, r2, lsl #1          @ per screen: last tick, parity, (+0x10) fine countdown
        svc #0x28                       @ GetSystemTick: r0 = low word
        ldr r1, [r5]
        str r0, [r5]
        sub r1, r0, r1
        ldr r3, [r5, #4]
        cmp r1, #0x340000               @ less than 0.76 of a 60 Hz frame (4481136 ticks): 120 Hz display
        movhs r3, #0
        eorlo r3, r3, #1
        ldr r0, [r5, #0x10]
        subs r0, r0, #1
        b cont
        .org 0x40
    lit_gsp: .word 0x2B39A8             @ (the original literal, same place)
        mov r2, #4                      @ bottom screen handler (0x10EE68)
        b common
    cont:
        strge r0, [r5, #0x10]
        movge r3, #0                    @ fine mode: the game sees every VBlank
        str r3, [r5, #4]
        cmp r3, #0
        popne {{{{r4, r5, r6, pc}}}}    @ hidden VBlank
        add r6, r4, r2
        ldr r1, [r6, #0x15C]            @ user VBlank callback of this screen
        cmp r1, #0
        movne r0, #0x400
        addne r0, r0, r2, lsr #2        @ 0x400 top, 0x401 bottom
        blxne r1
        ldr r0, [r6, #0x154]            @ VSync counter of this screen
        add r0, r0, #1
        str r0, [r6, #0x154]
        pop {{{{r4, r5, r6, pc}}}}
    lit_div: .word 0x{DIV:X}"""
if HZ120:
    REWRITES["DIV120"] = (0x10EE24, [
        0xE92D4010, 0xE59F4034, 0xE594115C, 0xE3510000, 0x13A00B01, 0x112FFF31, 0xE5940154, 0xE3A01105,
        0xE2800001, 0xE0C12091, 0xE1A02EC1, 0xE0421FC1, 0xE0811F81, 0xE0800001, 0xE5840154, 0xE8BD8010,
        0x002B39A8, 0xE92D4010, 0xE59F4034, 0xE5941160, 0xE3510000, 0x159F002C, 0x112FFF31, 0xE5940158,
        0xE3A01105, 0xE2800001, 0xE0C12091, 0xE1A02EC1, 0xE0421FC1, 0xE0811F81, 0xE0800001, 0xE5840158, 0xE8BD8010,
        0x002B39A8, 0x00000401], DIV_SRC)

# "Fine" mode (IE_FINE120=1, needs IE_HZ120=1): a converted scene sets FINE on each update, so on a 120 Hz display
# the divider shows it every VBlank and the scene updates at 120. The engine delta [0x08609B80] stays in 1/60 s units
# (D2, from the VSync-count thunk below: 0, 1, 0, 1 ... at 120): timers, sprite anims, 3D anim players, tweens and the
# play-time counter keep their speed, in 1/60 s steps. What should move every 1/120 s is done per system with HALF
# (field walk: FIELD120 gives steps = 1 on every update, WALK120 halves the step and cap, STUCK120). AFADE/VM30 step
# once per 4 VBlank counts (MASK). IE2: the same in ie2_match.py. Measured on the bench (azahar-rf core, mult 2):
# field scroll 1 px every 1/120 s (2 px every 1/60 s at 60), game state after the same real time = the 60 Hz one.
FINE120 = HZ120 and os.environ.get("IE_FINE120", "0") == "1"
# Interpolated 120 (IE_INTERP120=1, needs IE_HZ120=1, replaces fine mode): the logic stays the 60 fps mod and the
# pass in between only draws (see INTERP below). Uses the same D2 virtual count; MASK is 2 at 120 (see AFADE).
INTERP120 = HZ120 and not FINE120 and os.environ.get("IE_INTERP120", "0") == "1"
# M30 (INTERP120, matches): the match engine runs exactly as the original, one update of delta 2 per 1/30 s with the
# original constants (no LIVE60 rescaling), and the passes in between only draw: see "M30" at D2T_M.
WIDE = os.environ.get("IE_WIDE", "0") == "1"
# Matches in 16:9 (WIDEM, `IE_WIDEMATCH=1`, both games): MATCHW tells the emulator that the pitch is on the bottom screen. It then
# sends touches past the sides of the 320 px screen as x < 0 and x > 319; the game reads x without sign, and takes a negative last
# point as "no point yet" (TOUCH_WORDS). With x in 0-319 these words change nothing.
WIDEM = WIDE and os.environ.get("IE_WIDEMATCH", "0") == "1"
TOUCH_WORDS = {
    0x14B954: (0xE1DD00B0, 0xE1DD00F0),         # HID x -> DS x (code.bin, both games): ldrh -> ldrsh,
    0x14B968: (0xEEB80A40, 0xEEB80AC0),         # vcvt from s32,
    0x14B97C: (0xEEBC0AC0, 0xEEBD0AC0),         # vcvt to s32
}
TOUCH_WORDS1 = {
    0xB85C10: (0xE1D510B0, 0xE1D510F0),         # CMainPlayScreenAction, touch held: ldrh -> ldrsh
    0xB85C1C: (0xE1D510B0, 0xE1D510F0),
    0xB85C88: (0xE1D510B0, 0xE1D510F0),
    0xB7AB04: (0xE3500000, 0xE3700001),         # last point: "< 0" -> "== -1"
    0xB7AB08: (0xB2840034, 0x02840034),
    0xB7AB10: (0xB8800060, 0x08800060),
    0xBAF02C: (0xE1D680B0, 0xE1D680F0),         # CMainPlayScreenFormation (players moved before a kick-off;
                                                #   0xBAF118 keeps x for the release, only looked up among the buttons: as it was)
}
# The pitch's sprites (players, ball, names, cursors) are skipped outside x 0-255 (DS pixels) by one function (IE1 0xB58C3C, IE2
# 0xAEF0B0), and the marks over a player and the arrows to players out of sight are kept inside 0-255: with WIDEM both go to the
# sides of 16:9 (-42.7 to 298.7: skipped past -48 and 300, marks kept in -40 to 296).
CULL_WORDS1 = {
    0xB58C3C: (0xE0922000, 0xE2800030),
    0xB58C40: (0x4A000006, 0xE0922000),
    0xB58C44: (0xE3500C01, 0x52700F57),
    0xB58C48: (0xAA000004, 0x4A000004),
    0xAC0824: (0xE3510000, 0xE3710028),
    0xAC0828: (0xB3A01000, 0xB3E01027),
    0xAC082C: (0xE263CC01, 0xE263CF4A),
    0xAC0834: (0xB2631C01, 0xB2631F4A),
    0xAC1374: (0xE3500000, 0xE3700028),
    0xAC1378: (0xB3A00000, 0xB3E00027),
    0xAC1380: (0xE35000F0, 0xE3500F46),
    0xAC1384: (0xC3A000F0, 0xC3A00F46),
    0xAC14BC: (0xE3510000, 0xE3710028),
    0xAC14C0: (0xB3A01000, 0xB3E01027),
    0xAC14C4: (0xE2623C01, 0xE2623F4A),
    0xAC14CC: (0xB2621C01, 0xB2621F4A),
    0xAC15F8: (0xE3500000, 0xE3700028),
    0xAC15FC: (0xB3A00000, 0xB3E00027),
    0xAC1600: (0xE2623C01, 0xE2623F4A),
    0xAC1608: (0xB2620C01, 0xB2620F4A),
    0xAC1710: (0xE35C0000, 0xE37C0028),
    0xAC1714: (0xB3A0C000, 0xB3E0C027),
    0xAC1718: (0xE2617C01, 0xE2617F4A),
    0xAC1720: (0xB261CC01, 0xB261CF4A),
}
TOUCH_WORDS1.update(CULL_WORDS1)
# The world's sprites (characters, their shadows and marks) are not drawn with their feet outside x -16..271 (DS pixels), and 16:9
# shows -42.7 to 298.7: they appeared at once, well inside the picture. With WIDE: -64..319 (IE1 0xABBCF0, IE2 0xAF1A34). Drawing only.
WORLD_CULL1 = {
    0xABBCF0: (0xE2800010, 0xE2800040),
    0xABBCF4: (0xE3500E12, 0xE3500E18),
}
M30 = INTERP120 and os.environ.get("IE_M30", "1") == "1"
D2 = DIV + 0x20                # D2, carry, system tick of the last main-loop pass, HALF, MASK, OFS (virtual - real)
TOUCHED = D2 + 0x28            # INPUTI: the text window's touched mark, kept over the draw-only passes
M30N, KF = D2 + 0x20, D2 + 0x24       # M30: passes the mode still holds; part of the way this picture adds


# INTERP (INTERP120): at 120 the D2 virtual count gives the engine delta 0, 1, 0, 1: on a delta-1 pass (L) the field
# runs its normal 60 fps update; on a delta-0 pass (S, while HALF) input is skipped (INPUTI) and everything runs with
# delta 0, so the field mover does 0 steps and nothing moves, but the field update still rebuilds the picture (it
# never changes without that update). On L, after the dispatch, the render-facing state (field camera entry eye and
# target, the billboard/sprite nodes the characters are drawn from) is set to the midpoint of this update and the last
# one (MID*), and the true values go back at the next delta read (RESTI, from D2B): L shows mid(k-1, k), S shows k.
INT = 0x42FC00                 # +0 field L marker (FIELDI), +4 restore pending, +8 camera entry, +0xC 6 camera words,
                               # +0x24 node count, +0x28 nodes: 24 x (node, x, y, z): the true values of the last L pass
INT_N = 52                     # nodes, up to DIV (towns can have more than the 24 of the first version)
INT_MAX = 0x42F604             # limit of this pass's midpoints: INT_LIM, or 0 = only remember the true values
AN_MARK = 0x5AA5               # ANIM: half a step of this 3D animation is held back
CAMERA = 0x8609BA8            # match camera, whole pixels (x, y)
FADE_AT = 0x42FBB0             # per screen (bottom, top): level of the fade, last step, VBlank of the change, what was written; VBlank of the last pass
WCAM = 0x42FBA0                # the scroll the pitch view shows (x, y in 1/4096 px) and the VBlank of it
LINES_AT = 0x42FA20            # LSCR: scroll shown for the lines (2 words); LSTART from +0x20: 16 lines of 4 words (whose position,
#                                update count, x, y shown), then LTIP2's points (11 x, y)
STEP_AT = 0x42F7B0             # STB: quarters of a step kept
WHOLE = 0x42F7B4               # STQ: not 0 while something runs once per update of the match, not on every picture
BAN_AT = 0x42F620              # BAN: VBlank of the last pass, then from +8 the true x, y of the 48 elements of the 2D layer manager
MATCHON = 0x42F7AC             # MATCHW: the VBlank count while the pitch is on (as WORLD), 0 when it is not
BAN_SHOWN = 0x42F7C0           # BAN: the x, y it left in each of them (to 0x42F940; bench buffers of gpulog.py and hook.py overlap it)
SLIDE_AT = 0x42F9D0            # SLIDE: per moving stage model (2): 3 words shown last, 3 true ones
INT_LIM = 0x4000               # larger moves in 1/60 s (warps, cuts) are not interpolated
if INTERP120:
    # copy r1 words from [r3] to [r2] (r0, r1, r2, r3 clobbered)
    HOOKS["ICOPY"] = (None, None, None, f"""
    1:  ldr r0, [r3], #4
        str r0, [r2], #4
        subs r1, r1, #1
        bne 1b
        bx lr""")
    # restore the true values after an L pass showed midpoints (D2B, main-loop delta read; keeps r0, r8)
    HOOKS["RESTI"] = (None, None, None, f"""
        ldr ip, =0x{INT:X}
        ldr r1, [ip, #4]
        cmp r1, #0
        bxeq lr
        push {{r0, r4, r5, lr}}
        mov r1, #0
        str r1, [ip, #4]
        ldr r2, [ip, #8]
        add r3, ip, #0xC
        mov r1, #6
        bl @@ICOPY@@
        b @@RESTN@@
        .ltorg""")
    HOOKS["RESTN"] = (None, None, None, f"""
        ldr r5, [ip, #0x24]             @ node count
        add r3, ip, #0x28
    2:  subs r5, r5, #1
        popmi {{r0, r4, r5, pc}}
        ldr r2, [r3], #4
        add r2, r2, #0xC
        mov r1, #3
        bl @@ICOPY@@
        b 2b
        .ltorg""")
    # r2 = live words, r3 = saved words (advanced), r1 = count, r0 = limit (0: only save): saved = live,
    # live = midpoint of the saved and live values when they differ by less than the limit. Keeps r4, r5.
    HOOKS["LERP"] = (None, None, None, f"""
    1:  ldr ip, [r2]
        str r4, [sp, #-4]!
        ldr r4, [r3]
        str ip, [r3], #4
        sub r4, ip, r4                  @ live - saved
        add ip, r4, r0
        cmp ip, r0, lsl #1
        ldrlo ip, [r2]
        sublo ip, ip, r4, asr #1
        strlo ip, [r2]
        ldr r4, [sp], #4
        add r2, r2, #4
        subs r1, r1, #1
        bne 1b
        bx lr""")
    # nodes: [[0x86099E0]+0x28] list (+0x20 next), position +0xC/+0x10/+0x14 (r4 = node, r5 = count)
    HOOKS["MIDE"] = (None, None, None, f"""
        ldr ip, =0x{INT:X}
        str r5, [ip, #0x24]
        pop {{r0, r1, r2, r3, r4, r5, lr}}
        b 0xB5B5C8
        .ltorg""")
    HOOKS["MIDC"] = (None, None, None, f"""
    1:  cmp r4, #0
        cmpne r5, #{INT_N}
        beq @@MIDE@@
        ldr r0, [r3]
        str r4, [r3], #4
        subs r0, r0, r4
        movne r0, #0
        ldreq ip, =0x{INT_MAX:X}
        ldreq r0, [ip]
        add r2, r4, #0xC
        mov r1, #3
        bl @@LERP@@
        ldr r4, [r4, #0x20]
        add r5, r5, #1
        b 1b
        .ltorg""")
    HOOKS["MIDS"] = (None, None, None, f"""
        ldr r4, =0x86099E0
        ldr r4, [r4]
        cmp r4, #0
        ldrne r4, [r4, #0x28]
        ldr r3, =0x{INT + 0x28:X}
        mov r5, #0
        b @@MIDC@@
        .ltorg""")
    # camera entry: [mgr+0x5F0] * 0x130 + mgr, eye +0x68, target +0x74 (r0 = camera manager)
    HOOKS["MIDB"] = (None, None, None, f"""
        mov r1, #1
        str r1, [ip, #4]                @ restore pending
        ldr r3, [r0, #0x5F0]
        mov r2, #0x130
        mla r2, r3, r2, r0
        add r2, r2, #0x68
        ldr r3, [ip, #8]
        str r2, [ip, #8]
        subs r0, r3, r2
        movne r0, #0
        ldreq r0, =0x{INT_MAX:X}
        ldreq r0, [r0]
        add r3, ip, #0xC
        mov r1, #6
        bl @@LERP@@
        b @@MIDS@@
        .ltorg""")
    # main loop, render section: `bl 0xB5B5C8` (camera build; r0 = camera manager, r1 = delta). Only on a field L
    # pass (FIELDI marker) at 120.
    HOOKS["MID"] = (0xC18250, 0xEBFD0CDC, "bl", f"""
        push {{r0, r1, r2, r3, r4, r5, lr}}
        ldr ip, =0x{INT:X}
        ldr r2, [ip]
        mov r3, #0
        str r3, [ip]                    @ marker consumed
        ldr r3, =0x{D2 + 0xC:X}
        ldr r1, [r3, #4]                @ MASK: 1 = not at 120
        ldr r3, [r3]                    @ HALF
        cmp r1, #1
        cmpne r2, #0
        and r1, r3, #0x{INT_LIM:X}          @ no midpoint on this pass: still remember the true values, for the next one
        ldr r3, =0x{INT_MAX:X}
        str r1, [r3]
        bne @@MIDB@@
        pop {{r0, r1, r2, r3, r4, r5, lr}}
        b 0xB5B5C8
        .ltorg""")
    # field update 0xAD90E4: delta > 0 -> steps 1, 60 fps scene, both fine countdowns (every VBlank shown), marker
    del ENTRIES["FIELD"]
    HOOKS["FIELDI"] = (0xAD90FC, 0xC3A00002, "blgt", f"""
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        mov r0, #4
        str r0, [ip, #0x{FINE - FLAG:X}]
        str r0, [ip, #0x{FINE + 8 - FLAG:X}]
        ldr ip, =0x{INT:X}
        mov r0, #1
        str r0, [ip]
        bx lr
        .ltorg""")
    TXTKEY, TXTTOUCH = 0x861C714, 0x861C738     # IE1's text window (0x8615F64 + 0x2848): +0x3F68, +0x3F8C
    # main loop input block (the MATCH60 site 0xC17E68, `cmp r4, #0`): Z clear = skip input. Skipped on S passes.
    HOOKS["INPUTI"] = (0xC17E68, 0xE3540000, "bl", f"""
        cmp r4, #0
        bxne lr
        push {{r0, r1}}
        ldr ip, =0x{D2:X}
        ldr r0, [ip]                    @ D2 (this pass's delta)
        ldr ip, [ip, #0xC]              @ HALF
        cmp r0, #0
        movne ip, #0
        cmp ip, #0
        beq 1f
        @ S pass: the text window keeps its own copy of the keys pressed on the last update (0xAD0F4C: +0x3F68 pressed,
        @ +0x3F6A repeat, +0x3F8C touched) and reads it on every pass: one press completed the text and closed it too
        ldr ip, =0x{TXTKEY:X}
        mov r0, #0
        strh r0, [ip]
        strh r0, [ip, #2]
        ldr ip, =0x{TXTTOUCH:X}
        ldr r1, [ip]
        str r0, [ip]
        ldr ip, =0x{TOUCHED:X}
        cmp r1, #0
        strne r1, [ip]
        movs ip, #1                     @ Z clear = skip the input
        b 2f
        @ The next read of the keys (0xAD0F58) looks at the touched mark of the update before (-> pressed bit 0x4000, all
        @ that the "take out your stylus" text waits for): put it back
    1:  ldr ip, =0x{TOUCHED:X}
        ldr r1, [ip]
        cmp r1, #0
        movne r0, #0
        strne r0, [ip]
        ldrne ip, =0x{TXTTOUCH:X}
        strne r1, [ip]
        cmp ip, ip                      @ Z set = read the input
    2:  pop {{r0, r1}}
        bx lr
        .ltorg""")

    # Every pass must run the scene calculation (0x162EC0, called at 0xC18438, a fifth of a pass). A version of this build skipped
    # it on S passes: node matrices the draw already uses stayed one step back, so 3D characters changed size (8 px) and
    # running ones shifted 1 px sideways on every other picture, over a background that moved evenly (notes/relmove.py).

    # Field characters keep their size on screen: every pass scales each one by its depth from the camera (0xC14F2C ->
    # 0xABA82C), rounded to 1/176. An S pass sees the camera the L picture was drawn with, half an update nearer than the
    # 60 fps build's, so the rounding went up and down on every picture and the running characters looked double. Only
    # updates set the size.
    HOOKS["SIZE"] = (0xC15378, 0xEBFA952B, "bl", f"""
        ldr ip, =0x{D2:X}
        ldr r3, [ip]
        ldr ip, [ip, #0xC]              @ HALF
        cmp r3, #0
        movne ip, #0
        cmp ip, #0
        bxne lr
        b 0xABA82C
        .ltorg""")

    # The game draws the top screen twice, once per eye, also with the 3D slider at 0. At 120 the right eye is left out
    # then (6 % of a pass, and its GPU work): 0xC1866C reads a "no drawing" flag before the right eye's block.
    HOOKS["EYE"] = (0xC1866C, 0xEBF9C901, "bl", """
        ldr r0, =0x1FF81080             @ shared page: 3D slider (float)
        ldr r0, [r0]
        cmp r0, #0
        moveq r0, #1
        bxeq lr
        b 0xA8AA78
        .ltorg""")

    # 3D animations (skeletons, cutscene cameras, everything with a player object): every one advances its frame in
    # 0xC177BC (`frame += speed * steps`, 1/4096 frames). On an L pass half a step is held back, so the pose really is
    # the one of half an update before, and the S pass adds it: the frame after S is the 60 fps build's. The held half
    # is marked in the player's padding (+0x42, AN_MARK); at the end or loop point of an animation nothing is held.
    HOOKS["ANIM"] = (0xC177CC, 0xE0010190, "bl", f"""
        ldr ip, =0x{D2:X}
        ldr r3, [ip, #0xC]              @ HALF
        cmp r3, #0
        ldrne r3, [ip]                  @ updates this pass
        ldrh ip, [r4, #0x42]
        eor ip, ip, #0x{AN_MARK >> 8:X}00
        eors ip, ip, #0x{AN_MARK & 0xFF:X}             @ eq: half a step is held
        mov ip, #0
        streqh ip, [r4, #0x42]
        addeq r2, r2, r0, asr #1        @ whatever this pass is, first give it back
        b @@ANIM2@@
        .ltorg""")
    HOOKS["ANIM2"] = (None, None, None, f"""
        mul r1, r0, r1                  @ (speed * steps, as before)
        subs r3, r3, #1                 @ only on an L pass (HALF, 1 update) that moves
        bxne lr
        cmp r1, #0
        bxle lr
        ldr r3, [r4, #0x34]             @ end frame
        add ip, r1, r2
        cmp ip, r3
        bxge lr
        sub r1, r1, r0, asr #1
        ldr ip, =0x{AN_MARK:X}
        strh ip, [r4, #0x42]
        bx lr
        .ltorg""")
    # Event3D also moves up to two models by itself, a constant step per update (0xAC7FF4, IE2 0xA30DD8: entry r4, step +0x10, updates
    # left +0xC): a stage that slides under characters running on the spot. Its position would step at 60 under a camera at 120, so it
    # is shown like the animations: half a step held back on L, given on S. What was shown and what is true are kept aside, per
    # coordinate: when the position read back is not the one shown (a script moved the model), nothing is given.
    HOOKS["SLIDE"] = (0xAC8110, 0xEB022C20, "bl", f"""
        push {{r0, r1, r4, r5, r6, r7, r8, lr}}
        ldr ip, =0x{D2:X}
        ldr r0, [ip]
        ldr r1, [ip, #0xC]              @ HALF
        ldrh r6, [r4, #0xC]             @ r6 != 0: hold half a step (an L pass, and not the last step)
        cmp r0, #1
        movne r6, #0
        cmp r1, #0
        moveq r6, #0
        ldr r5, =0x{SLIDE_AT:X}
        add r7, r7, r7, lsl #1
        add r5, r5, r7, lsl #3
        add r7, sp, #0x24               @ the caller's new x, y, z (the ones it read are 12 bytes on)
        mov r8, #3
    1:  ldr r0, [r7, #12]
        ldr r1, [r7]
        ldr r2, [r5]
        ldr r3, [r5, #12]
        cmp r0, r2
        subeq r3, r3, r2
        addeq r1, r1, r3
        str r1, [r5, #12]
        cmp r6, #0
        ldrne r3, [r4, #0x10]
        subne r1, r1, r3, asr #1
        str r1, [r5], #4
        str r1, [r7], #4
        add r4, r4, #4
        subs r8, r8, #1
        bne 1b
        str r1, [sp, #0x20]
        ldr r2, [sp, #0x24]
        ldr r3, [sp, #0x28]
        pop {{r0, r1, r4, r5, r6, r7, r8, lr}}
        b 0xB53198
        .ltorg""")
    # Event3D (special moves): GATE's EVENT3D cave for 120. L: the same FLAG 2/3 count, plus both fine countdowns; S:
    # FLAG kept through the GATE's step of this pass, no clock tick (Z clear).
    HOOKS["EV120"] = (None, None, None, f"""
        ldr ip, =0x{D2:X}
        cmp r1, #0
        streq r1, [ip, #-0x{D2 - FINE:X}]      @ loading, or the animation is over: 30 Hz at once (what follows counts passes),
        streq r1, [ip, #-0x{D2 - FINE - 8:X}]       @ and tick the clock
        bxeq lr
        ldr r1, [ip]
        ldr r2, [ip, #0xC]              @ HALF
        ldr ip, =0x{FLAG:X}
        cmp r1, #0
        movne r2, #0
        cmp r2, #0
        ldr r1, [ip]
        addne r1, r1, #1
        strne r1, [ip]
        bxne lr
        b @@EV120B@@
        .ltorg""")
    HOOKS["EV120B"] = (None, None, None, f"""
        mov r2, #4
        str r2, [ip, #0x{FINE - FLAG:X}]
        str r2, [ip, #0x{FINE + 8 - FLAG:X}]
        ands r0, r1, #1
        add r2, r0, #2
        str r2, [ip]
        bx lr""")

# INTERP120 in matches (live play and duels: the match logic 0xB7B3AC runs once per update, not by the delta). The
# match process 0xB84FCC calls the logic, then b85718, the banners (DEC), b7b0e8, b7bd30, the render pass b79fa4
# (r1 = "logic ran": sprite anims step by the delta and positions refresh) and the per-player countdowns (DEC).
# MLOG on its `bl 0xB7B3AC`: an S pass (delta 0 while HALF) skips the logic and returns 1 with DEC 0 (banners and
# countdowns skipped, the sprites redrawn from the true positions with 0 anim steps) and re-arms FLAG (2), so the
# next L pass still counts as a 60 Hz update (DEC = LPAR). An L pass runs the logic; after a 60 Hz match update
# (FLAG 2) both fine countdowns are set (divider shows every VBlank), and while HALF, when the logic recorded a new
# replay-ring entry, MARM is set: everything the pitch view 0xB383B8 places on this pass is shown half way (HMID).
# The view turns world into whole DS pixels (0xB58C68) and hands them to a few setters that keep 1/4096 px: sprite
# elements 0xB70D44 (shadows, cursors, name tags) and 0xB711AC, player billboards 0xB59FEC, models 0xB58BEC (pitch,
# ball). An L pass stores the average of what the last S pass showed and the new value, so half pixels are drawn;
# the S pass stores the true value again, so nothing has to be put back and the logic never sees a midpoint.
# (The first version averaged the replay ring and the camera, in whole pixels: slow players stood still on half of the
# pictures and moved up to 1 px against the pitch.) Touch/keys: INPUTI.
MARM = 0x42F600                # HM_LIM on an L pass that shows midpoints, else 0
MSTEP = MARM + 8               # match: 1 on L passes, 0 on S passes (per-pass counters after the logic)
HGATE = SAVE                   # MARM while the pitch view draws, 0 outside
HM_LIM = 0x20000 if M30 else 0x18000   # moves of 24+ px in 1/60 s (repositioning, cuts, another object's element): no midpoint
if INTERP120 and LIVE60:
    assert not MATCH60, "SAVE is INTERP120's HGATE"
    HOOKS["HPIT"] = (0xB7A034, 0xEBFEF8DF, "bl", f"""
        push {{r4, lr}}
        ldr r4, =0x{HGATE:X}
        ldr ip, =0x{MARM:X}
        ldr ip, [ip]
""" + ("""        cmp ip, #0
        moveq ip, #1                    @ nothing half way, but still marked (see FRA)
""" if M30 else "") + f"""        str ip, [r4]
""" + (f"""        push {{r3}}
        ldr ip, =0x{WCAM:X}
        ldr r3, =0x{CAMERA:X}
        ldr r3, [r3]
        lsl r3, r3, #12
        bl @@HMID@@
        ldr r3, =0x{CAMERA + 4:X}
        ldr r3, [r3]
        lsl r3, r3, #12
        add ip, ip, #4
        bl @@HMID@@
        ldr r3, =0x2B3AFC
        ldr r3, [r3]
        str r3, [ip, #4]                @ and the VBlank it was drawn at
        pop {{r3}}
""" if M30 else "") + f"""        bl 0xB383B8
        mov ip, #0
        str ip, [r4]
        pop {{r4, pc}}
        .ltorg""")
    # [ip] = r3, or the midpoint of [ip] and r3 when the gate is open and they differ by less than it; r3 = stored
    HOOKS["HMID"] = (None, None, None, f"""
        push {{r0, r1, r2}}
        ldr r0, =0x{HGATE:X}
        ldr r0, [r0]
        ldr r1, [ip]
        sub r1, r3, r1
        add r2, r1, r0
        cmp r2, r0, lsl #1
        """ + ("""sublo r3, r3, r1, asr #1""" if not M30 else f"""bhs 1f
        ldr r0, =0x{KF:X}
        ldr r0, [r0]
        sub r3, r3, r1
        mul r1, r0, r1
        add r3, r3, r1, asr #12
    1:  ldr r0, =0x{HGATE:X}
        ldr r0, [r0]
        cmp r0, #0
        orrne r3, r3, #1                @ the mark""") + f"""
        str r3, [ip]
        pop {{r0, r1, r2}}
        bx lr
        .ltorg""")
    for _n, _a, _o, _s, _off in (("HEX", 0xB70E0C, 0xED800A07, "s0", 0x1C), ("HEY", 0xB70E1C, 0xEDC00A08, "s1", 0x20),
                                 ("HGX", 0xB7122C, 0xED800A02, "s0", 8), ("HGY", 0xB7123C, 0xEDC00A03, "s1", 0xC)):
        HOOKS[_n] = (_a, _o, "bl", f"""
        push {{lr}}
        vmov r3, {_s}
        add ip, r0, #0x{_off:X}
        bl @@HMID@@
        vmov {_s}, r3
        pop {{pc}}""")
    if M30:
        # The setters above keep 1/4096 pixel, but the two drawers of flat sprites (elements 0xAB51F0: cursors, names, shadows;
        # billboards 0xABA82C: players) cut a position to a whole DS pixel, and again after x 1.25: all of them moved in whole
        # pixels over a pitch (a model) that does not. HMID leaves what the pitch view places with an odd 1/4096: a position with a
        # fraction is drawn as it is, whole ones (menus, text, gauges) at the same pixels as before.
        for _n, _a, _o, _at, _s in (("FRAY", 0xAB54D0, 0xED8D0A01, 4, "s18"), ("FRAX", 0xAB54F0, 0xED8D0A00, 0, "s1"),
                                    ("FRBY", 0xABAB2C, 0xED8D0A03, 12, "s21"), ("FRBX", 0xABAB4C, 0xED8D0A02, 8, "s1")):
            HOOKS[_n] = (_a, _o, "bl", f"""
            vldr s2, [sp, #{_at}]           @ not cut yet
            vcvt.s32.f32 s3, s2
            vcvt.f32.s32 s3, s3
            vcmp.f32 s2, s3
            vmrs APSR_nzcv, fpscr
            vmulne.f32 s0, s2, {_s}
            vstr s0, [sp, #{_at}]
            bx lr""")
        # Sprites that lie on the ground (flag 0x1000: place in the world, whole pixels) are turned into screen pixels with the
        # camera's whole pixels, not by the pitch view: the scroll of the picture instead.
        for _n, _a, _o, _x, _y in (("WSPR", 0xAB5338, 0xEE105A10, "r6", "r5"), ("WSPB", 0xABAA98, 0xEE106A10, "fp", "r6")):
            HOOKS[_n] = (_a, _o, "bl", f"""
        vmov {_y}, s0
        ldr r1, =0x{WCAM:X}
        ldr r2, [r1, #8]
        ldr r3, =0x2B3AFC
        ldr r3, [r3]
        sub r3, r3, r2
        cmp r3, #8                      @ only while the pitch view draws
        bxhi lr
        ldr r3, =0x{CAMERA:X}
        ldr r2, [r3]
        ldr r0, [r1]
        add {_x}, {_x}, r2, lsl #12
        sub {_x}, {_x}, r0
        orr {_x}, {_x}, #1
        ldr r2, [r3, #4]
        ldr r0, [r1, #4]
        add {_y}, {_y}, r2, lsl #12
        sub {_y}, {_y}, r0
        orr {_y}, {_y}, #1
        bx lr
        .ltorg""")
    HOOKS["HBB"] = (0xAC11CC, 0xEB026386, "bl", """
        cmp r1, #0
        ble 0xB59FEC
        push {r4, r5, r6, lr}
        ldr r4, [r0, #0x20]
        add r5, r1, r1, lsl #3
        add r4, r4, r5, lsl #2
        sub r4, r4, #0x24
        ldr r5, [r4, #0xC]
        ldr r6, [r4, #0x10]
        bl 0xB59FEC
        ldr r3, [r4, #0xC]
        str r5, [r4, #0xC]
        add ip, r4, #0xC
        bl @@HMID@@
        ldr r3, [r4, #0x10]
        str r6, [r4, #0x10]
        add ip, r4, #0x10
        bl @@HMID@@
        pop {r4, r5, r6, pc}""")
    HOOKS["HMOD"] = (0xB58C34, 0xEB02E569, "bl", """
        push {r3, lr}
        add ip, r0, #0x54
        mov r3, r1
        bl @@HMID@@
        add ip, ip, #4
        mov r3, r2
        bl @@HMID@@
        add ip, ip, #4
        pop {r3, lr}
        b @@HMID@@""")
    # after the logic (r0 = its result, r4 = ring index before it, {{r4, lr}} pushed)
    HOOKS["MLOG2"] = (None, None, None, f"""
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        cmp r1, #2                      @ a 60 Hz match update (LIVE / DUEL)
        popne {{r4, pc}}
        mov r1, #4
        str r1, [ip, #0x{FINE - FLAG:X}]
        str r1, [ip, #0x{FINE + 8 - FLAG:X}]
        ldr r1, [ip, #0x{D2 + 0xC - FLAG:X}]   @ HALF
        ldr r2, =0x{MGR:X}
        ldr r3, [r2, #0xC1C]            @ newest ring entry
        cmp r1, #0
        cmpne r3, r4
        ldrne r1, =0x{HM_LIM:X}
        ldrne r2, =0x{MARM:X}
        strne r1, [r2]
        pop {{r4, pc}}
        .ltorg""")
    HOOKS["MLOGL"] = (None, None, None, f"""
        push {{r4, lr}}
        ldr ip, =0x{MARM:X}
        mov r2, #0
        str r2, [ip]
        mov r2, #1
        str r2, [ip, #8]                @ MSTEP 1
        ldr r4, =0x{MGR:X}
        ldr r4, [r4, #0xC1C]
        bl 0xB7B3AC
        b @@MLOG2@@
        .ltorg""")
    HOOKS["MLOGS"] = (None, None, None, f"""
        ldr ip, =0x{FLAG:X}
        ldr r2, [ip]
        cmp r2, #0
        movne r2, #2
        strne r2, [ip]                  @ still a 60 Hz scene at the next L pass (DEC = LPAR)
        mov r0, #0
        str r0, [ip, #8]                @ DEC 0, result 0
        str r0, [ip, #0x{MSTEP - FLAG:X}]  @ MSTEP 0
        str r0, [ip, #0x{MARM - FLAG:X}]
        bx lr
        .ltorg""")
    if M30:
        # M30N (counted down by every pass) = 3 in live play and duels, 2 in the other states of the match process: those
        # stay at 30 as in the 60 fps build, but when something else opens the gate there (a fade), their updates must
        # not come at 60 either (seen: 2-3 updates 1/60 s apart after a duel).
        HOOKS["MLOG2"] = (None, None, None, f"""
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        cmp r1, #2                      @ live play or a duel (LIVE, DUEL)
        movne r1, #2
        strne r1, [ip, #0x{M30N - FLAG:X}]
        popne {{r4, pc}}
        ldr r1, [ip, #0x{D2 + 0xC - FLAG:X}]   @ HALF: 0 on the first such update (30 Hz until now)
        ldr r2, =0x{MGR:X}
        ldr r3, [r2, #0xC1C]            @ newest ring entry
        cmp r1, #0
        cmpne r3, r4
        b @@MARK@@
        .ltorg""")
        # ne: show what is on the way (KF); then keep the mode and both fine countdowns up
        HOOKS["MARK"] = (None, None, None, f"""
        movne r1, #0x{HM_LIM:X}
        moveq r1, #0
        str r1, [ip, #0x{MARM - FLAG:X}]
        mov r1, #4
        str r1, [ip, #0x{FINE - FLAG:X}]
        str r1, [ip, #0x{FINE + 8 - FLAG:X}]
        mov r1, #3
        str r1, [ip, #0x{M30N - FLAG:X}]
        pop {{r4, pc}}""")
        HOOKS["MLOGL"] = (None, None, None, f"""
        push {{r4, lr}}
        ldr ip, =0x{FLAG:X}
        mov r2, #0
        str r2, [ip, #0x{MARM - FLAG:X}]
        ldr r4, [ip]
        cmp r4, #2
        moveq r4, #1
        streq r4, [ip]                  @ only LIVE / DUEL make it 2 during the logic
        mov r2, #1
        str r2, [ip, #0x{MSTEP - FLAG:X}]  @ MSTEP 1
        str r2, [ip, #8]                @ DEC 1
        ldr r4, =0x{MGR:X}
        ldr r4, [r4, #0xC1C]
        bl 0xB7B3AC
        b @@MLOG2@@
        .ltorg""")
        HOOKS["MLOGS"] = (None, None, None, f"""
        push {{r4, lr}}
        ldr ip, =0x{FLAG:X}
        mov r0, #0                      @ result 0: no update
        str r0, [ip, #8]                @ DEC 0
        str r0, [ip, #0x{MSTEP - FLAG:X}]  @ MSTEP 0
        ldr r1, [ip, #0x{M30N - FLAG:X}]
        cmp r1, #2
        movlt r1, #2
        strlt r1, [ip, #0x{M30N - FLAG:X}]
        poplt {{r4, pc}}
        mov r1, #2
        str r1, [ip]                    @ the gate stays open
        ldr r1, [ip, #0x{KF - FLAG:X}]
        cmp r1, #0                      @ ne
        b @@MARK@@
        .ltorg""")
        # Lines drawn with the stylus (0xAB3C14 draws 16 of them, world points under the whole-pixel camera) are made again on
        # every pass by 0xB7BD30, from the player's true position to what is left of the points. Shown like that, a line runs
        # ahead of its player and slides over the pitch 30 times a second. LSCR gives them the scroll the pitch is shown
        # with, LSTART the position the player is shown at (same steps as HMID's: KF of what is left).
        HOOKS["LSCR"] = (0xAB3C78, 0xE58D0004, "bl", f"""
        push {{r4, lr}}
        ldr r4, =0x{HGATE:X}
        ldr ip, =0x{MARM:X}
        ldr ip, [ip]
        cmp ip, #0
        moveq ip, #1                    @ nothing half way, but still marked (or a line went to whole pixels one picture in 4)
        str ip, [r4]
        ldr ip, =0x{LINES_AT:X}
        ldr r3, [sp, #8]
        bl @@HMID@@
        str r3, [sp, #8]
        add ip, ip, #4
        mov r3, r0
        bl @@HMID@@
        str r3, [sp, #12]
        mov r3, #0
        str r3, [r4]
        pop {{r4, pc}}
        .ltorg""")
        # While a line is being drawn the game adds a point every 8 pixels only, so the line grew in jumps. LTIP draws it up to
        # the stylus on every pass: a copy of the points with the stylus (read now, 0x14B914) as the last one. The real points
        # do not change. Less than 4 pixels from the last point the stylus takes its place (or the arrow would turn wildly).
        HOOKS["LTIP"] = (None, None, None, f"""
        push {{r0, r1, r2, r3, r4, r5, r6, r7, r8, lr}}
        sub sp, sp, #16
        mov r6, r4                      @ player
        ldrb r0, [r6, #0x179]
        cmp r0, #10                     @ full: the game takes no more
        bhs 9f
        mov r0, sp
        bl 0x14B914                     @ x, y, touched, valid (halfwords)
        cmp r0, #0
        bne 9f
        ldrh r0, [sp, #4]
        cmp r0, #0
        beq 9f
        ldr r4, =0x{HGATE:X}
        ldr r0, =0x{MARM:X}
        ldr r0, [r0]
        cmp r0, #0
        moveq r0, #1
        str r0, [r4]
        ldr r0, =0x{LINES_AT:X}
        ldr r1, [r0]
        str r1, [sp, #8]
        ldr r1, [r0, #4]
        str r1, [sp, #12]               @ the scroll of the last picture, as LSCR keeps it (-x, y)
        ldr r5, =0x{CAMERA:X}
        ldr r3, [r5]
        lsl r3, r3, #12
        rsb r3, r3, #0
        add ip, sp, #8
        bl @@HMID@@
        {"ldrsh" if WIDEM else "ldrh"} r2, [sp]
        rsb r2, r3, r2, lsl #12         @ stylus in the world as this picture shows it
        ldr r3, [r5, #4]
        lsl r3, r3, #12
        add ip, sp, #12
        bl @@HMID@@
        ldrh r1, [sp, #2]
        add r3, r3, r1, lsl #12
        mov r0, #0
        str r0, [r4]
        b @@LTIP2@@
    9:  add sp, sp, #16
        pop {{r0, r1, r2, r3, r4, r5, r6, r7, r8, lr}}
        b 0xB37378
        .ltorg""")
        HOOKS["LTIP2"] = (None, None, None, f"""
        add r0, sp, #8
        str r0, [sp]
        add r0, sp, #12
        str r0, [sp, #4]
        ldr r0, =0x{MGR:X}
        mov r1, r6
        bl 0xA9C530                     @ kept where a point of a line may be, as the game does
        ldr r0, [sp, #64]               @ first point left, end
        ldr r1, [sp, #68]
        ldr r4, =0x{LINES_AT + 0x120:X}
        str r4, [sp, #64]
    1:  ldr r2, [r0], #4
        str r2, [r4], #4
        cmp r0, r1
        bne 1b
        ldr r0, [sp, #8]
        ldr r1, [sp, #12]
        ldr r2, [r4, #-8]
        sub r2, r0, r2
        asr r2, r2, #12
        mul r3, r2, r2
        ldr r2, [r4, #-4]
        sub r2, r1, r2
        asr r2, r2, #12
        mul r5, r2, r2
        add r3, r3, r5
        cmp r3, #16
        sublo r4, r4, #8
        str r0, [r4], #4
        str r1, [r4], #4
        str r4, [sp, #68]
        add sp, sp, #16
        pop {{r0, r1, r2, r3, r4, r5, r6, r7, r8, lr}}
        b 0xB37378
        .ltorg""")
        HOOKS["LSTART"] = (0xB7BDE4, 0xEBFEED63, "bl", f"""
        push {{r0, r1, r2, r3, r4, r5, lr}}
        and r5, r5, #15                 @ player slot
        ldr r4, =0x{LINES_AT + 0x20:X}
        add r4, r4, r5, lsl #4
        ldr r5, [sp, #32]               @ the player's position
        ldr r1, =0x{D2:X}
        ldr r0, [r1, #0x18]             @ updates so far
        ldr r2, [r4]
        ldr r3, [r4, #4]
        str r5, [r4]
        str r0, [r4, #4]
        sub r3, r0, r3
        cmp r2, r5
        movne r3, #99
        ldr r1, =0x{MARM:X}
        ldr r0, [r1]
        cmp r3, #2
        movhi r0, #0                    @ not drawn on the last update: the true position
        cmp r0, #0
        moveq r0, #1
        ldr r1, =0x{HGATE:X}
        str r0, [r1]
        add ip, r4, #8
        ldr r3, [r5]
        bl @@HMID@@
        add ip, ip, #4
        ldr r3, [r5, #4]
        bl @@HMID@@
        mov r0, #0
        str r0, [r1]
        add r4, r4, #8
        str r4, [sp, #32]
        pop {{r0, r1, r2, r3, r4, r5, lr}}
        ldr ip, [r7, #0x24]             @ match process: slot of the player whose line is being drawn, or -1
        cmp ip, r5
        beq @@LTIP@@
        b 0xB37378
        .ltorg""")
        # radius of a touch ripple, 1 + 16 * frame (r0): the quarters on the way to it (the frame is already counted on S)
        HOOKS["RIPR"] = (0xB7BE68, 0xE0870200, "bl", f"""
        ldr ip, =0x{MARM:X}
        ldr r1, [ip]
        cmp r1, #0
        addeq r0, r7, r0, lsl #4
        ldreq r1, [r4, #8]              @ the caller loaded it just before
        bxeq lr
        ldr r1, [ip, #0x{MSTEP - MARM:X}]
        add r0, r0, r1
        sub r0, r0, #2
        ldr ip, =0x{D2:X}
        ldr r1, [ip, #4]
        ands r1, r1, #3
        moveq r1, #4
        add r0, r1, r0, lsl #2
        cmp r0, #0
        movlt r0, #0
        add r0, r7, r0, lsl #2
        ldr r1, [r4, #8]
        bx lr
        .ltorg""")
        # blinks and pulses of the pitch view (tired players' shadows, the banner, the glow of a chosen player): one step per
        # pass in the original, one per update here
        HOOKS["CNTA"] = (0xB38A20, 0xE2811001, "bl", f"""
        ldr ip, =0x{DELTA:X}
        ldr ip, [ip]
        cmp ip, #0
        addne r1, r1, #1
        subeq r0, r0, #1
        bx lr
        .ltorg""")
        HOOKS["CNTB"] = (0xB38A48, 0xE2800001, "bl", f"""
        ldr ip, =0x{DELTA:X}
        ldr ip, [ip]
        cmp ip, #0
        addne r0, r0, #1
        bx lr
        .ltorg""")
    # Per-pass counters after the logic, in calls that also draw (so they run on S passes): the duel command
    # blink in 0xB7B0E8 ([0x0860AE28+8] += 1, an effect 0xAC2C14 every 16) is skipped on S (BLINK, on the nop at
    # 0xB7B138, Z set = skip); the touch ripples in 0xB7BD30 (4 entries at proc+0xA4: delay +0xC, frame +0xE) step
    # by MSTEP (RIPD, RIPF).
    HOOKS["BLINK"] = (0xB7B138, 0xE320F000, "bl", f"""
        ldr ip, =0x{MSTEP:X}
        ldr ip, [ip]
        cmp ip, #0
        moveq r0, #0
        cmp r0, #0
        bx lr
        .ltorg""")
    HOOKS["RIPD"] = (0xB7BE44, 0x12400001, "blne", f"""
        ldr ip, =0x{MSTEP:X}
        ldr ip, [ip]
        sub r0, r0, ip
        bx lr
        .ltorg""")
    HOOKS["RIPF"] = (0xB7BE5C, 0xE2801001, "bl", f"""
        ldr ip, =0x{MSTEP:X}
        ldr ip, [ip]
        add r1, r0, ip
        bx lr
        .ltorg""")
    HOOKS["MLOG"] = (0xB84FF4, 0xEBFFD8EC, "bl", f"""
        ldr ip, =0x{D2:X}
        ldr r2, [ip]                    @ D2
        ldr r3, [ip, #0xC]              @ HALF
        cmp r2, #0
        movne r3, #0
        cmp r3, #0
        bne @@MLOGS@@
        b @@MLOGL@@
        .ltorg""")

# INTERP120's virtual VSync count (both games). A pass is placed in time by the system tick of the last VBlank (DIV
# keeps it), in halves of 1/60 s, not by assuming that L and S passes alternate: t = halves shown so far, updates run =
# ceil(t / 2). t odd: an update ran and the picture is the midpoint of the last two (L); t even after 1 half: draw only,
# the true state (S); t even after 2 halves (a pass that missed a VBlank): an update ran, the true state is shown. So a
# late pass still shows the right moment, where the first version gave a double step and no midpoint (HALF off).
#   D2+0 updates this pass (= engine delta), +4 t & 1, +8 tick of the last pass's VBlank, +0xC HALF (-1: midpoint on an
#   L pass / draw only when delta is 0), +0x10 MASK, +0x14 OFS (virtual - real count), +0x18 updates counted,
#   +0x1C passes in a row of 2 halves: after 30 of them (a 60 Hz display, or a device that cannot do 120) t is made even,
#   or every picture could stay a midpoint; the update count does not change
# Not fine (both countdowns out) or a 60 Hz display: updates = the real delta, HALF 0, as in the 60 fps build.
# MASK (30 Hz steps of AFADE / VM30, `tst VBlank count, MASK`, step on zero): 1 where one count is one update; else 0 or
# -1 from the updates counted, because the VBlank count's parity says nothing then.
D2T_A = f"""
        mov r4, r0                      @ real count
        ldr ip, =0x{D2:X}
        ldr r0, [ip, #-0x{D2 - DIV:X}]         @ tick of the last VBlank (top screen)
        ldr r2, [ip, #8]
        str r0, [ip, #8]
        sub r0, r0, r2                  @ ticks between the VBlanks of the last pass and this one
        ldr r3, [ip, #0x14]
        add r2, r4, r3
        sub r3, r2, r8                  @ real delta (r8 = the loop's last virtual count)
        lsl r1, r3, #1
        ldr r2, [ip, #-0x{D2 - FINE:X}]        @ fine countdown
        cmp r2, #0
        ldrne r2, =1917                 @ 2^32 / 2240568 (half a 60 Hz frame)
        addne r0, r0, #0x110000
        umullne lr, r1, r0, r2          @ halves, rounded
        ldrne r2, [ip, #4]              @ t & 1 before (0 when not fine: eq)
"""
D2T_B = """
        add r0, r2, r1                  @ t now
        add lr, r0, #1
        rsb r2, r2, lr, lsr #1          @ updates = ceil(t / 2) - ceil(before / 2)
        str r2, [ip]
        and r0, r0, #1
        str r0, [ip, #4]
        cmp r1, #2
        ldreq lr, [ip, #0x1C]
        addeq lr, lr, #1
        movne lr, #0
        str lr, [ip, #0x1C]
        cmp lr, #30                     @ half a second at 60 Hz: show true states
        movhs r0, #0
        strhs r0, [ip, #4]
        cmp r1, #1
        moveq r0, #1
        rsb r0, r0, #0
        str r0, [ip, #0xC]              @ HALF
        b @@D2E@@"""
# M30. While the match process runs live play or a duel (its hook MLOG keeps M30N up), t counts quarters of the original's
# 1/30 s: an update (delta 2) runs when t passes a multiple of 4 and the picture is t/4 of the way to the new state, so
# 1/4, 2/4, 3/4 and the state itself on a 120 Hz display (1/2 and itself at 60). KF = how much of what is left between the
# last picture and the new state this picture adds (1/4096): the setters keep the last picture, nothing else is stored.
if M30:
    D2T_B = """
        ldr lr, [ip, #0x20]
        subs lr, lr, #1
        strge lr, [ip, #0x20]
        bge @@D2M@@
        and r2, r2, #1""" + D2T_B
    HOOKS["D2N"] = (None, None, None, """
        ands r0, r0, #3
        str r0, [ip, #4]
        moveq r1, #0x1000               @ t = 4: the new state itself
        beq 1f
        cmp r2, #0
        lslne r1, r0, #10               @ an update ran: t/4 of the way from the old state
        bne 1f
        cmp lr, #1                      @ else h of the 4 - t quarters that were left
        ldreq r0, =0x556
        movne r0, #0x800
        mul r1, r0, r1
    1:  str r1, [ip, #0x24]
        mvn r0, #0
        str r0, [ip, #0xC]              @ HALF
        mov r0, #0
        b @@D2E@@
        .ltorg""")
    HOOKS["D2M"] = (None, None, None, """
        ldr lr, [ip, #4]
        and lr, lr, #3
        add r0, lr, r1                  @ t now
        add r2, r0, #3
        lsr r2, r2, #2
        cmp lr, #0
        subne r2, r2, #1                @ updates
        lsl r2, r2, #1
        str r2, [ip]
        b @@D2N@@""")
D2T_C = """
        ldr r1, [ip, #0x18]
        add r1, r1, r2
        str r1, [ip, #0x18]
        cmp r0, #0
        cmpeq r2, r3
        and r1, r1, #1
        rsbne r1, r1, #0
        moveq r1, #1
        str r1, [ip, #0x10]             @ MASK
        add r0, r8, r2                  @ virtual count
        sub r3, r0, r4
        str r3, [ip, #0x14]
        """ + ("b @@FADEW@@" if M30 else "pop {r4, pc}") + """
"""
# Fades (black or white over a screen: the DS's master brightness, -16..16, kept at 0x2A60F8 / +4 for the bottom / top
# screen and drawn as a rectangle of alpha level / 16) change every 1/30 s. The pictures in between go on with the same
# step, in quarters: same start, end and length. The word keeps the level as the game writes it, with a fraction (1/16)
# in its top 4 bits, which the drawing code (FADE_WORDS, code.bin) reads by rotating them in: a word written by the game
# itself reads as before, so nothing depends on these caves being there. Tail of D2E: r0 = result, r4 = real VBlank count.
FADEW = f"""
        push {{r0, r5, r6, r7}}
        ldr r5, =0x{FADE_AT:X}
        ldr r6, =0x2A60F8
        ldr r7, [ip, #0xC]              @ HALF
        mov ip, #2
    1:  ldr r0, [r6]
        ldr r1, [r5, #0xC]
        cmp r0, r1
        beq 2f
        ldr r1, [r5]                    @ the game wrote a level during the last pass
        str r0, [r5]
        sub r1, r0, r1
        add r2, r1, #4
        cmp r2, #8
        movhi r1, #0                    @ a jump, not a fade
        str r1, [r5, #4]
        ldr r2, =0x{FADE_AT + 0x20:X}
        ldr r2, [r2]
        str r2, [r5, #8]
    2:  ldr r0, [r5]
        ldr r1, [r5, #8]
        sub r2, r4, r1                  @ 1/120 s since then
        cmp r2, #8
        movhs r2, #0                    @ it stays there
        cmp r2, #3
        movhi r2, #3
        and r2, r2, r7
        ldr r1, [r5, #4]
        mul r2, r1, r2
        add r2, r2, r0, lsl #2
        lsl r2, r2, #2                  @ level in 1/16
        cmp r0, #0
        rsblt r2, r2, #0
        cmp r2, #16
        movlt r2, #16                   @ not past the end, and the sign stays
        cmp r2, #256
        movgt r2, #256
        cmp r0, #0
        moveq r2, #0
        rsblt r2, r2, #15
        ror r2, r2, #4
        str r2, [r6], #4
        str r2, [r5, #0xC]
        add r5, r5, #0x10
        subs ip, ip, #1
        bne 1b
        str r4, [r5]
        pop {{r0, r5, r6, r7}}
        pop {{r4, pc}}
        .ltorg"""
if M30:
    HOOKS["FADEW"] = (None, None, None, FADEW)
if INTERP120:
    HOOKS["D2E"] = (None, None, None, D2T_C)
    HOOKS["D2C"] = (None, None, None, D2T_B)
    HOOKS["D2B"] = (None, None, None, "\n        bl @@RESTI@@" + D2T_A + """
        b @@D2C@@
        .ltorg""")
    HOOKS["D2"] = (0xA8A980, 0xE51FF004, "b", """
        push {r4, lr}
        bl 0x1BFC84
        ldr r1, =0xC18B84               @ the main loop's delta read, every other caller gets the real count
        ldr r2, [sp, #4]
        cmp r2, r1
        popne {r4, pc}
        b @@D2B@@
        .ltorg""")
if FINE120:
    # nngxGetVSyncCount thunk 0xA8A980 (`ldr pc, [pc, #-4]` -> `b`): calls the real one (code.bin 0x1BFC84) and, only
    # when it returns to the main loop's delta read (0xC18B84), returns a *virtual* VSync count instead that advances
    # by D2: the loop then stores D2 as the engine delta itself (`delta = count - r8`, r8 = its last count), so every
    # reader of [0x08609B80] sees 1/60 s units with no other change (the CRO file cannot repoint them: its literal
    # pools are filled by relocation at load). OFS = virtual - real count (0 at first: the virtual count starts as
    # the real one). D2B/D2C: HALF (fine mode at 120 = the real delta is 1 in less than 0.76 of a 60 Hz frame), D2
    # = (real delta + carry) >> 1 then, else the real delta; MASK for AFADE/VM30.
    HOOKS["D2C"] = (None, None, None, f"""
        ldrlo r2, [ip, #4]              @ the game sees 120 VBlanks/s: halve with carry
        addlo r1, r1, r2
        andlo r2, r1, #1
        strlo r2, [ip, #4]
        asrlo r1, r1, #1
        str r1, [ip]                    @ D2
        sbc r2, r2, r2                  @ HALF: -1 while the game runs at 120 (fine mode), else 0
        str r2, [ip, #0xC]
        and r2, r2, #2
        orr r2, r2, #1
        str r2, [ip, #0x10]             @ MASK: VBlank-count mask of the 30 Hz steps (AFADE, VM30): 1, or 3 at 120
        add r0, r8, r1                  @ virtual count = the loop's last one + D2
        sub r3, r0, r4
        str r3, [ip, #0x14]             @ OFS
        pop {{r4, pc}}""")
    HOOKS["D2B"] = (None, None, None, f"""
        mov r4, r0                      @ real count
        svc #0x28                       @ r0 = system tick (low word), r1 clobbered
        ldr ip, =0x{D2:X}
        ldr r2, [ip, #8]
        str r0, [ip, #8]
        sub r0, r0, r2                  @ ticks since the last main-loop pass
        ldr r3, [ip, #0x14]             @ OFS
        add r2, r4, r3
        sub r1, r2, r8                  @ real delta (r8 = last virtual count = last real + OFS)
        cmp r1, #1
        cmpeq r0, #0x340000             @ delta 1 in less than 0.76 of a 60 Hz frame: lo = fine mode at 120
        b @@D2C@@
        .ltorg""")
    HOOKS["D2"] = (0xA8A980, 0xE51FF004, "b", f"""
        push {{r4, lr}}
        bl 0x1BFC84
        ldr r1, =0xC18B84
        ldr r2, [sp, #4]                @ the caller's lr
        cmp r2, r1
        popne {{r4, pc}}
        b @@D2B@@
        .ltorg""")
if FINE120:
    del ENTRIES["FIELD"]
    # field update 0xAD90E4 (r1 = its delta, now D2): `movgt r0, #2` -> `bl`: steps = 1 when D2 > 0, and also on the
    # D2 = 0 updates while HALF (fine at 120): the walk then moves every update by half a step (WALK120).
    HOOKS["FIELD120"] = (0xAD90FC, 0xC3A00002, "bl", f"""
        ldr ip, =0x{D2 + 0xC:X}
        ldr r0, [ip]                    @ HALF
        cmp r1, #0
        movgt r0, #1
        cmp r0, #0
        bxeq lr                         @ steps 0 (eq: the next `movle r0, #0` keeps it)
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]                    @ 60 fps scene (gate open)
        mov r0, #4
        str r0, [ip, #0x{FINE - FLAG:X}]              @ and converted for 120: both screens' fine countdowns
        str r0, [ip, #0x{FINE + 8 - FLAG:X}]
        mov r0, #1                      @ steps = 1 (gt: `movle` skipped)
        cmp r0, #0
        bx lr
        .ltorg""")
    # actor "stuck" check (WORDS 0xB4D5C8, step length doubled at 60): x4 while HALF (half steps again).
    HOOKS["STUCK120"] = (0xB4D5C8, 0xE35B0000, "bl", f"""
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF
        lsl r0, r0, #1
        cmp ip, #0
        lslne r0, r0, #1
        cmp fp, #0                      @ the moved compare (0xB4D5CC is a nop again)
        bx lr
        .ltorg""")
    # walk step cap 0xAD87FC: r6 = speed * steps, r0 = distance to the look-ahead target - 0x11. 60 fps: cap halved
    # (WORDS); fine at 120: step and cap halved again. The `movgt` at 0xAD8800 moves into the cave.
    HOOKS["WALK120"] = (0xAD87FC, 0xE1560000, "bl", f"""
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF
        asr r0, r0, #1
        cmp ip, #0
        asrne r6, r6, #1
        asrne r0, r0, #1
        cmp r6, r0
        movgt r6, r0
        bx lr
        .ltorg""")

if FINE120:
    # The field's other readers of steps ([field+0x1888], 1 per update in the 60 fps mod: the 120 Hz rule of three
    # would be 0.5, so steps stays 1 for the player's walk and these two follow D2 / halve instead):
    # MOVE2 0xAD8A24: second walk path (speed * steps, capped by distance; the party followers) halved while HALF.
    HOOKS["MOVE2"] = (0xAD8A24, 0xE1570005, "bl", f"""
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF
        cmp ip, #0
        asrne r7, r7, #1
        cmp r7, r5
        movgt r7, r5
        bx lr
        .ltorg""")
    # CDOWN 0xAD934C: per-actor countdown [obj+0x2E] -= steps: D2 while HALF.
    HOOKS["CDOWN"] = (0xAD934C, 0xE5981000, "bl", f"""
        ldr r1, [r8]
        ldr ip, =0x{D2:X}
        ldr r2, [ip, #0xC]              @ HALF (r2 is loaded next by the caller)
        cmp r2, #0
        ldrne r1, [ip]                  @ D2
        bx lr
        .ltorg""")

# IE1 match (only with MATCH60): live-play branch of the match process 0xB7B3AC
MATCH_HOOKS = {
    # end of the live-play branch (after manager/ball/player updates): this is a 60 fps scene
    "MATCH": (0xB7BB24, 0xE320F000, "bl", f"""
        ldr ip, =0x{FLAG:X}
        mov r1, #2
        str r1, [ip]
        bx lr
        .ltorg"""),
    # match process 0xB84FCC: run the match logic 0xB7B3AC once per 2 VBlanks (acc += delta, run when
    # acc >= 2), with the engine delta seen as 2 inside it, so the logic runs exactly as the original
    # 30 Hz game; on the other updates it is skipped (returns 0) and only rendering runs.
    # The renderer draws the ball and the players from the newest entry of the replay ring that the
    # logic records every update (0xB63894: manager+0xC1C index, +0xC18 count, 90 entries; ball
    # records 0x2C bytes at +0xEF4, 22 player records 0x28 bytes (copy of player+0xC0) at +0x1E6C).
    # At 60: after a logic update the newest entry shows the midpoint between the last two updates
    # (true values saved in SAVE); on the skipped update the true values go back. So the screen moves
    # every VBlank, one VBlank behind, and the ring (replays) and the logic always see true values.
    # The camera (CAM, whole pixels, moved by the logic) gets the same treatment.
    # Input: see INPUT below.
    "LOGIC": (0xB84FF4, 0xEBFFD8EC, "bl", f"""
        b logic
        b pass                          @ PASS entry (cave + 4)
        b input                         @ INPUT entry (cave + 8)
    pass:
        push {{r0, lr}}
        bl restore
        pop {{r0, lr}}
        b 0xA8A980
    input:                              @ Z clear = skip reading input this pass
        cmp r4, #0
        bxne lr
        push {{r0}}
        ldr ip, =0x{NEXT:X}
        ldr r0, [ip]
        cmp r0, #0
        mov r0, #0
        str r0, [ip]
        pop {{r0}}
        bx lr
    logic:
        push {{r4, r5, r6, r7, r8, r9, r10, lr}}
        mov r9, r0
        mov r10, r1
        ldr r4, =0x{DELTA:X}
        ldr r5, [r4]
        ldr r6, =0x{ACC:X}
        ldr r2, [r6]
        add r2, r2, r5
        cmp r2, #2
        bge 1f
        str r2, [r6]                    @ skipped update: true values back on screen, no logic
        mov r0, #1
        str r0, [r6, #4]
        mov r0, #0
        str r0, [r6, #8]
        bl restore
        mov r0, #0
        pop {{r4, r5, r6, r7, r8, r9, r10, pc}}
    1:  mov r2, #0
        str r2, [r6]
        str r2, [r6, #4]
        bl restore
        ldr r0, =0x{CAM:X}
        ldr r1, [r0]
        ldr r2, [r0, #4]
        ldr ip, =0x{SAVE:X}
        str r1, [ip, #{S_PCAM}]
        str r2, [ip, #{S_PCAM + 4}]
        ldr r7, =0x{MGR:X}
        ldr r8, [r7, #0xC1C]
        cmp r5, #2
        movlt r2, #2
        strlt r2, [r4]                  @ the logic sees delta 2, like the original
        mov r0, r9
        mov r1, r10
        bl 0xB7B3AC
        str r5, [r4]
        mov r9, r0
        ldr r1, =0x{FLAG:X}             @ live play ran (FLAG = 2): the next pass is a skipped one
        ldr r1, [r1]
        cmp r1, #2
        moveq r1, #1
        movne r1, #0
        str r1, [r6, #8]
        cmp r5, #1                      @ 60 fps update: show the midpoint until the next one
        bne 2f
        ldr r0, [r7, #0xC1C]
        cmp r0, r8
        beq 2f
        ldr r1, [r7, #0xC18]
        cmp r1, #2
        blge mid
    2:  mov r0, r9
        pop {{r4, r5, r6, r7, r8, r9, r10, pc}}

    restore:
        ldr ip, =0x{SAVE:X}
        ldr r0, [ip]
        cmp r0, #0
        bxeq lr
        mov r1, #0
        str r1, [ip]
        ldr r2, =0x{CAM:X}
        ldr r1, [ip, #{S_CAM}]
        str r1, [r2]
        ldr r1, [ip, #{S_CAM + 4}]
        str r1, [r2, #4]
        ldr r1, [ip, #{S_BALL}]
        str r1, [r0]
        ldr r1, [ip, #{S_BALL + 4}]
        str r1, [r0, #4]
        ldr r1, [ip, #{S_BALL + 8}]
        str r1, [r0, #8]
        ldr r1, [ip, #{S_BALL + 12}]
        str r1, [r0, #0x14]
        ldr r1, [ip, #{S_BALL + 16}]
        strh r1, [r0, #0x22]
        ldr r0, [ip, #4]
        add ip, ip, #{S_PL}
        mov r2, #22
    3:  ldr r1, [ip], #4
        str r1, [r0]
        ldr r1, [ip], #4
        str r1, [r0, #4]
        ldr r1, [ip], #4
        str r1, [r0, #8]
        ldr r1, [ip], #4
        strh r1, [r0, #0x18]
        add r0, r0, #0x28
        subs r2, r2, #1
        bne 3b
        bx lr

    mid:                                @ r0 = newest ring index
        push {{r4, r5, r6, r7, r8, lr}}
        ldr r7, =0x{MGR:X}
        subs r1, r0, #1
        addlt r1, r1, #90
        ldr ip, =0x{SAVE:X}
        mov r2, #0x2C                   @ ball entries
        add r3, r7, #0xE00
        add r3, r3, #0xF4
        mla r4, r0, r2, r3
        mla r5, r1, r2, r3
        str r4, [ip]
        add ip, ip, #{S_BALL}
        mov r6, #0
        bl midw                         @ x
        mov r6, #4
        bl midw                         @ y
        mov r6, #8
        bl midw                         @ height
        mov r6, #0x14
        bl midw                         @ height (copy used by the sprites)
        mov r6, #0x22
        bl midh                         @ spin angle
        ldr ip, =0x{SAVE:X}
        mov r2, #0x370                  @ player entries (22 x 0x28 per ring entry)
        add r3, r7, #0x1E00
        add r3, r3, #0x6C
        mla r4, r0, r2, r3
        mla r5, r1, r2, r3
        str r4, [ip, #4]
        add ip, ip, #{S_PL}
        mov r8, #22
    4:  mov r6, #0
        bl midw                         @ x
        mov r6, #4
        bl midw                         @ y
        mov r6, #8
        bl midw                         @ height
        mov r6, #0x18
        bl midh                         @ facing angle
        add r4, r4, #0x28
        add r5, r5, #0x28
        subs r8, r8, #1
        bne 4b
        ldr ip, =0x{SAVE:X}             @ camera
        ldr r0, =0x{CAM:X}
        ldr r2, [r0]
        str r2, [ip, #{S_CAM}]
        ldr r3, [ip, #{S_PCAM}]
        add r3, r3, r2
        asr r3, r3, #1
        str r3, [r0]
        ldr r2, [r0, #4]
        str r2, [ip, #{S_CAM + 4}]
        ldr r3, [ip, #{S_PCAM + 4}]
        add r3, r3, r2
        asr r3, r3, #1
        str r3, [r0, #4]
        pop {{r4, r5, r6, r7, r8, pc}}

    midw:                               @ word [r4+r6] = mean of newest [r4+r6] and previous [r5+r6], true value to [ip], ip += 4
        push {{r0, r1, r2}}
        ldr r0, [r4, r6]
        str r0, [ip], #4
        ldr r1, [r5, r6]
        subs r2, r0, r1
        rsblt r2, r2, #0
        cmp r2, #0x40000                @ a jump of 64+ px (repositioning): no midpoint
        addlt r1, r1, r0
        asrlt r1, r1, #1
        strlt r1, [r4, r6]
        pop {{r0, r1, r2}}
        bx lr

    midh:                               @ same for a u16 angle (shortest way round)
        push {{r0, r1, r2}}
        ldrh r0, [r4, r6]
        str r0, [ip], #4
        ldrh r1, [r5, r6]
        sub r2, r0, r1
        lsl r2, r2, #16
        add r1, r1, r2, asr #17
        strh r1, [r4, r6]
        pop {{r0, r1, r2}}
        bx lr
        .ltorg"""),
    # 0xB79FA4 (render pass after the logic): the 2D sprite manager 0xB383B8 only steps sprite anims
    # (by the engine delta) and refreshes positions when the logic ran; on skipped updates say it ran.
    "SPRITES": (0xB7A030, 0xE1A01005, "bl", f"""
        ldr r1, =0x{SKIP:X}
        ldr r1, [r1]
        orr r1, r1, r5
        bx lr
        .ltorg"""),
}
MATCH_ENTRIES = {
    # ina_main1 main loop, each pass, right before the delta is read (`bl nngxGetVSyncCount` thunk,
    # after the previous pass was drawn): put the true values back, so a midpoint is never left on
    # screen when the match process stops being updated (duel prompt) and input sees true values.
    "PASS": (0xC18B80, 0xEBF9C77E, "bl", "LOGIC", 4),
    # same loop, before reading keys/touch and dispatching them to the input handlers (`cmp r4, #0;
    # bne` skips that block, the game's own path): skip it on passes whose match logic will be
    # skipped, so handlers and the logic get input once per 2 VBlanks, exactly like the original.
    "INPUT": (0xC17E68, 0xE3540000, "bl", "LOGIC", 8),
}
MATCH_WORDS = {}
# IE1 live match play at real 60 Hz (LIVE60): the match logic 0xB7B3AC runs every VBlank with delta 1,
# and its per-update speeds, timers and rates are rescaled (LIVE_WORDS, LIVE_REWRITES).
LPAR = FLAG + 4                # live play: parity of the 60 Hz updates (flips on each one)
DEC = FLAG + 8                 # 1 on updates that do a 30 Hz tick (always at 30), 0/1 in turn at 60: per-update
                               # timers subtract DEC instead of 1, so they last the same real time
LIVE_HOOKS = {
    # end of the live-play branch of 0xB7B3AC (a nop): this scene runs at 60 (FLAG = 2) and LPAR flips.
    # Only r0 and ip are used (the branch goes on with `b 0xB7BB40`, which reloads r0).
    "LIVE": (0xB7BB24, 0xE320F000, "bl", f"""
        ldr ip, =0x{FLAG:X}
        ldr r0, [ip, #4]
        eor r0, r0, #1
        str r0, [ip, #4]
        mov r0, #2
        str r0, [ip]
        bx lr
    tick:                               @ cave + 0x1C: TICK (r0 = mgr, r1 = 0)
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        bxeq lr                         @ 60 Hz live play: the clock ticks on every other update only
        b 0xB37C80
        .ltorg"""),
}
SCALE = FLAG + 0x10           # original LOGIC_MOVE_STEP (mgr+0x155E4) and ball dt (mgr+0x155E8), 0 until seen
LIVE_HOOKS.update({
    # 0xB7B3AC, first call of every match update (`bl 0xB824B8`, always runs): DEC for this update, and the
    # match's step sizes for it. FLAG 0 (30 Hz update): DEC = 1, steps = originals (first seen value kept in
    # SCALE). FLAG > 0 (1 VBlank after a 60 Hz live update): DEC = LPAR, steps halved. LOGIC_MOVE_STEP scales
    # every player's max speed (0xB6A370, 0xAA2370); the ball dt is added to the ball's time [+0x44] by the
    # ball controller ([mgr+0xB3C], dt copy at +8), and the ball's position and height are closed-form in t.
    "DEC": (0xB7B3C4, 0xEB001C3B, "bl", f"""
        push {{r0, r1, r2, r3}}
        ldr ip, =0x{FLAG:X}
        ldr r0, [ip]
        cmp r0, #0
        ldrne r1, [ip, #4]
        moveq r1, #1
        str r1, [ip, #8]                @ DEC
        ldr r3, =0x{MGR + 0x155E4:X}
        add ip, ip, #0x10               @ SCALE
        ldr r1, [ip]
        cmp r1, #0
        ldreq r1, [r3]
        streq r1, [ip]                  @ first time: keep the original move step
        cmp r0, #0
        asrne r1, r1, #1
        str r1, [r3]
        ldr r1, [ip, #4]
        cmp r1, #0
        ldreq r1, [r3, #4]
        streq r1, [ip, #4]              @ and the ball dt
        cmp r0, #0
        asrne r1, r1, #1
        str r1, [r3, #4]
        ldr r3, =0x{MGR:X}
        ldr r3, [r3, #0xB3C]
        cmp r3, #0
        strne r1, [r3, #8]              @ ball controller's copy of dt
        pop {{r0, r1, r2, r3}}
        b 0xB824B8
        .ltorg"""),
    # 0xB84FCC (match process): tail call of 0xA9B890 after each logic update = per-player countdowns
    # (+0xFE, +0xD2/+0xD4, +0x104, +0x106, +0x118, +0x102, +0x10A): only on DEC updates
    "TAIL": (0xB8505C, 0xEAFC5A0B, "b", """
        ldr ip, =0x{0:X}
        ldr ip, [ip]
        cmp ip, #0
        bne 0xA9B890
        bx lr
        .ltorg""".format(DEC)),
})
DUEL60 = os.environ.get("IE_DUEL60", "1") == "1"     # IE1 duels (match state 11) with real 60 Hz logic
if DUEL60:
    LIVE_HOOKS.update({
        # 0xB7B3AC, state 11 (duel: intro sub 10/11, command prompt sub 12, ...): `ldrb r0, [r4, #0xd]` at the
        # head of its sub-state switch. This update is a 60 Hz one: FLAG = 2, LPAR flips (DEC alternates).
        "DUEL": (0xB7B4D4, 0xE5D4000D, "bl", f"""
            ldr ip, =0x{FLAG:X}
            ldr r0, [ip, #4]
            eor r0, r0, #1
            str r0, [ip, #4]
            mov r0, #2
            str r0, [ip]
            ldrb r0, [r4, #0xD]
            bx lr
            .ltorg"""),
    })
# per-update timers: name: (address, original word, condition of the original, instruction using ip = DEC).
# The word becomes `bl<cond>` to a cave `ldr ip, =DEC; ldr ip, [ip]; <instruction>; bx lr` (flags kept).
DEC_SITES = {
    # 0xA93A28 (per player, from the manager update): player+0x100 timer, `subgt r1, r2, #1`
    "T_P100": (0xA93CBC, 0xC2421001, "gt", "sub r1, r2, ip"),
    # 0xA94E18 (steering): player+0x108 "give up" countdown (compared with distance / max speed)
    "T_P108": (0xA952A4, 0xE2400001, "", "sub r0, r0, ip"),
    # 0xA94E18: stamina recovery counter [player+0x94+0x18] counts up to [+0x1A]
    "T_STAM": (0xA957F4, 0xE2800001, "", "add r0, r0, ip"),
    # 0xAA2370 (state 9 speed profile): phase player+0x115 (0..7) steps once per update
    "T_P115": (0xAA24A8, 0xE2800001, "", "add r0, r0, ip"),
    # 0xB37768 manager update: mgr+0x15572 timeout countdown
    "T_M572": (0xB378A4, 0xE2411001, "", "sub r1, r1, ip"),
    # 0xA97xxx dribble: phase counter (0..15, acts below 7) steps once per update
    "T_DRIB": (0xA975FC, 0xE2800001, "", "add r0, r0, ip"),
    # 0xB83048 (states sharing the live branch, so at 60 too): end countdown [proc+0x10] of state 0x23 and of
    # 0x29/0x2B (goal celebration). Found in IE2 first (player report: celebration too fast), same code here.
    "T_PR10A": (0xB83080, 0xE2400001, "", "sub r0, r0, ip"),
    "T_PR10B": (0xB83234, 0xE2400001, "", "sub r0, r0, ip"),
}
# per-update decisions with a random roll: name: (call site, original `bl` word, function). On updates
# without DEC the call is skipped and returns 0 (= "no action now", the path the original takes when
# the roll fails), so the decision is tried at the original rate per real second.
DEC_CALLS = {
    # 0xA9A028 (player state handler, flag +0x17C & 0x40): 0xAABFE4 rolls rand(100) (and rand(30) in
    # 0xAA9A20) to act now; measured 222 rolls vs 35 in the original over 1200 VBlanks without this
    # (session 6b: "R_AABFE4": (0xA9A09C, 0xEB0047D0, 0xAABFE4), gating the AI decision 0xAABFE4 itself. Replaced
    # by THINK: 0xAABFE4 is not only a roll, skipping it made the player re-think on the next update.)
    # 0xB84FCC (match process, every state): 0xB4DD38(0x8614AF0, 0) = 2D banner/text layer manager (48 entries
    # of 0x48 at +0x24: start delay +8, move timer +0x34 with velocity +0x38/+0x3C, lifetime +0xA, anim
    # frame +7, all per update, e.g. the duel's "Roba el balon" banner holds the duel intro, sub 11, for 12
    # VBlanks). Run it on DEC updates only: banners keep the original 30 Hz steps and timing.
    "R_B4DD38": (0xB8500C, 0xEBFF2349, 0xB4DD38),
}
for _n, (_a, _o, _f) in DEC_CALLS.items():
    LIVE_HOOKS[_n] = (_a, _o, "bl", f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        moveq r0, #0
        bxeq lr
        b 0x{_f:X}
        .ltorg""")
for _n, (_a, _o, _c, _i) in DEC_SITES.items():
    LIVE_HOOKS[_n] = (_a, _o, "bl" + _c, f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        {_i}
        bx lr
        .ltorg""")
LIVE_HOOKS.update({
    # 0xB37768 manager update, AI think section 0xB37AF0-0xB37B94: the priority player [mgr+0xB4D] or, round robin
    # from [mgr+0xB4C], the first player whose +0x117 "re-think" flag is set runs 0xA93058 -> 0xA93178 (next
    # action, 0xA9A028 -> 0xAABFE4 decisions with rand(100)/rand(30)). One decision per update, so at 60 Hz the
    # teams decided twice as often (0xAABFE4 rolls 87 vs 32 in zeus_ko over 1200 VBlanks). Run the section on
    # DEC updates only: decisions at the original rate and quantization; [mgr+0xB54] then counts DEC updates,
    # so its threshold stays at the original 10 (session 6b had raised it to 20).
    "THINK": (0xB37AF0, 0xE2847C0B, "bl", f"""
        add r7, r4, #0xB00
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        bxne lr
        b 0xB37B94
        .ltorg"""),
})
LIVE_ENTRIES = {
    # 0xB7B3AC, start of every match update: match clock tick 0xB37C80 (clock 0x8639EE0 += [mgr+0xB50] = 12,
    # two countdowns at mgr+0x154C0 -= 12, [mgr+0xBD8] -= 1) once per 2 updates while live play runs at 60
    "TICK": (0xB7B424, 0xEBFEF215, "bl", "LIVE", 0x1C),
}
LIVE_WORDS = {
    # (session 6b: 0xB37B6C [mgr+0xB54] threshold 10 -> 20. Not needed with THINK: it counts DEC updates now.)
}
LIVE_STEP2 = os.environ.get("IE_LIVE_STEP2", "1") == "1"   # step 2: accelerations and per-update factors
if LIVE_STEP2:
    # Static (also seen by the few match states that stay at 30: kick-off positioning, etc.)
    LIVE_WORDS.update({
        0xAA3A94: (0x266, 0x133),            # literal: accel per update = M*0.15 -> 0.075 (M halved too: /4)
        0xA957A4: (0x266, 0x133),            # literal: A94E18 accel floor, same
        0xAA98C4: (0xE3A0107B, 0xE3A0103D),  # 0xAA98A0 braking: M*0x7B -> M*0x3D per update
        0xA955B0: (0xE0808080, 0xE04881C8),  # sharp turn: speed*0.75 per update -> speed*0.875 (sqrt 0.866)
        0xA955BC: (0xC2800B01, 0xC2800C02),  # sharp turn: heading +0x71C per update -> +0x390
        0xA955C0: (0xC2800FC7, 0xC2800E19),
        0xA955C4: (0xD2800B3E, 0xD2800B3F),  # and -0x71C -> -0x390
        0xA955C8: (0xD28000E4, 0xD2800070),
        0xC196C8: (0xE2400B02, 0xE2400B01),  # rolling ball: speed -= 0x800 per update -> 0x400
        0xC1978C: (0xE08002C2, 0xE0800342),  # ball spin angle += speed>>5 per update -> >>6
        0xAA1E8C: (0xE351001E, 0xE351003D),  # mgr+0x15594 AI cycle of 31 updates -> 62
    })
if M30 and LIVE60:
    # original logic: of LIVE60 only the marks stay (this update was live play or a duel: FLAG 2) and the banner layer
    # (R_B4DD38), which the match process also calls on draw-only passes: DEC is 1 on updates, 0 on those.
    for _n in ["DEC", "TAIL", "THINK", *DEC_SITES]:
        del LIVE_HOOKS[_n]
    LIVE_ENTRIES, LIVE_WORDS = {}, {}
    LIVE_HOOKS["LIVE"] = (0xB7BB24, 0xE320F000, "bl", f"""
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        bx lr
        .ltorg""")
    if DUEL60:
        LIVE_HOOKS["DUEL"] = (0xB7B4D4, 0xE5D4000D, "bl", f"""
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        ldrb r0, [r4, #0xD]
        bx lr
        .ltorg""")
        # Not only 4 and 11: a shot on its way (13), the goalkeeper (15), the fade before a 3D scene (5) and every other
        # state of the match process had no mark and stayed at 30 pictures (seen on the Retroid: a whole shot prompt at 30).
        LIVE_HOOKS["DUEL"] = (0xB7B428, 0xE5D4000C, "bl", f"""
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        ldrb r0, [r4, #0xC]
        bx lr
        .ltorg""")
if LIVE60:
    assert not MATCH60, "IE_MATCH60 and IE_LIVE60 both hook 0xB7BB24"
    HOOKS.update(LIVE_HOOKS)
    ENTRIES.update(LIVE_ENTRIES)
if MATCH60:
    HOOKS.update(MATCH_HOOKS)
    ENTRIES.update(MATCH_ENTRIES)

# IE1 adventure phase (field, map, pause menu and every menu screen opened from it) at 60 (session 10, MENU60):
# the main loop dispatches each phase's screen manager (vt+0x1C, r1 = 0 main / 1 sub screen); the adventure
# manager's dispatcher 0xB926BC runs [mgr+0x2C]/[mgr+0x30] (CMainAdventureScreenMap + CSubAdventureScreen in the
# field, CSubAdventureScreenCmdMenu in the pause menu, the menu screens behind it). In matches another manager
# runs instead. Measured (menucmp.py): menu animations step by the engine delta, so the gate alone is right.
# The cave opens the gate only while the main screen [mgr+0x2C] is one of ADV_VT1.
MENU60 = os.environ.get("IE_MENU60", "1") == "1"
# main screens (vtables = address of the GetName slot) during which the adventure phase runs at 60: the field
# map (field, pause menu, submenus) and the menu screens opened from it. Not listed (stay at 30 as before):
# story 3D scenes (CMainAdventureScreenEvent3D), mini-games, wireless/tournament screens.
ADV_VT1 = [
    0xC34044,                                   # CMainAdventureScreenMap
    0xC32E04, 0xC32F10, 0xC33398, 0xC3384C,     # MenuScreen Item, Shop, Equip, Binder
    0xC338C4, 0xC3393C, 0xC33D70, 0xC340BC,     # Emblem, Tokkun, Uniform, Waza_den
    0xC344A4, 0xC34530, 0xC345A8, 0xC34D9C,     # EnterName, Formation, GlobalMap, CharaSelect
    0xC34E14, 0xC34E8C, 0xC354A8, 0xC35AF8,     # EmblemCheck, ReplaceUnit, SpecialCommand, TokkunCharaSelect
    0xC35DC8,                                   # Waza_denCharaSelect
    0xC32E7C, 0xC35310, 0xC35634, 0xC356DC, 0xC35770,   # Save (and the vtables that share its GetName)
]
# Overworld in 16:9 (WIDE, `IE_WIDE=1`): tells the emulator (widescreen.txt, `field_flag`) that the overworld is on. While the
# main screen is CMainAdventureScreenMap and the sub screen CSubAdventureScreen (the map) or the pause menu's (the
# team panel, the world still under the orders), each pass of the adventure dispatcher leaves the VBlank count here;
# with any other pair (menu screens, story 3D scenes) it leaves 0; while a screen is being replaced (a null pointer)
# it leaves the word alone. When the phase ends (match) nobody writes it and it goes stale.
WORLD = 0x42FA0C
MENUON = 0x42FA08              # address of the game's count of open pause menu windows while the world is on, else 0 (`field_menu`):
                               # the emulator reads the count itself when a picture is drawn, a copy made here would be a picture late
MENUS1, MENUS2 = 0x8655B14, 0x85B2D7C       # that count, IE1 and IE2 (pushed by 0xB509E8 in IE1)
VBL_COUNT = 0x2B3AFC           # code.bin: the VBlank count every VSync wait is built on (60 a second on a 120 Hz display too)


def world_text(main_vt, sub_vt, pause_vt, menus, back):
    """Cave WORLD, the last thing ADV does: r0 = manager; r2, r3, ip free; r1 kept for the moved `cmp r1, #0`."""
    return f"""
        ldr r2, [r0, #0x2C]
        ldr r3, [r0, #0x30]
        cmp r2, #0
        cmpne r3, #0
        beq world
        ldr r2, [r2]
        ldr r3, [r3]
        ldr ip, =0x{main_vt:X}
        cmp r2, ip
        bne 1f
        ldr ip, =0x{sub_vt:X}
        cmp r3, ip
        ldrne ip, =0x{pause_vt:X}
        cmpne r3, ip
    1:
        mov r2, r3                      @ (the flags stay)
        ldr ip, =0x{VBL_COUNT:X}
        ldreq r3, [ip]
        orreq r3, r3, #1                @ (never 0 while it is on)
        movne r3, #0
        ldr ip, =0x{WORLD:X}
        str r3, [ip]
        ldreq r3, =0x{menus:X}           @ (r3 is 0 otherwise)
        ldreq ip, =0x{pause_vt:X}
        cmpeq r2, ip                    @ the pause menu's panel is still there: the menu's last picture may be too
        ldreq r3, =0x{WORLD:X}           @ (not 0 now)
        ldr ip, =0x{MENUON:X}
        str r3, [ip]
    world:
        cmp r1, #0                      @ ADV's moved instruction
        b 0x{back:X}
        .ltorg"""


if MENU60 and WIDE:
    HOOKS["WORLD"] = (None, None, None, world_text(0xC34044, 0xC33024, 0xC3503C, MENUS1, 0xB926C0))
if MENU60:
    # At 120 every picture is shown in the menus too (MENU120): S passes bring delta 0, so what steps by the delta keeps its pace.
    ADVFINE = f"""
        mov r2, #4
        str r2, [ip, #0x{FINE - FLAG:X}]
        str r2, [ip, #0x{FINE + 8 - FLAG:X}]""" if M30 and os.environ.get("IE_MENU120", "1") == "1" else ""
    HOOKS["ADV"] = (0xB926BC, 0xE3510000, "b", f"""
        ldr r2, [r0, #0x2C]             @ main screen (r2, r3, ip are free here)
        cmp r2, #0
        beq done
        ldr r2, [r2]                    @ its vtable
        adr ip, table
    next:
        ldr r3, [ip], #4
        cmp r3, #0
        beq done
        cmp r3, r2
        bne next
        ldr ip, =0x{FLAG:X}
        mov r2, #2
        str r2, [ip]{ADVFINE}
    done:
        cmp r1, #0                      @ moved instruction
        b {"@@WORLD@@" if WIDE else "0xB926C0"}
    table:
        .word {", ".join(f"0x{v:X}" for v in ADV_VT1)}, 0
        .ltorg""")

# IE1 title screen (session 11, TITLE60, `IE_TITLE60=0` = off): the title manager's dispatcher 0xAC6360 (same
# bytes as the adventure one, shared by every manager that uses the generic class) opens the gate while the main
# screen is CMainTitleScreenInit (logo intro + Nueva partida/Continuar/Conexion menu). Its logo/menu layouts step by a
# constant dt 1.0 per update in the sub screen's layout list (0xB04ED4: `vldrne s16, =1.0` at 0xB04EFC): TDT gives
# dt 0.5 when the engine delta is 1. State 5 (fade-out after a choice, per-update fader) stays at 30. The idle countdown to the attract demo ([screen+0x28] in state 4, -1 per update
# at 0xB13B2C) gets +1 back on every other 60 Hz update (HPAR parity, the hexagon menu's word: never both at once).
TITLE60 = os.environ.get("IE_TITLE60", "1") == "1"
# Screen fader real-time at 60 (session 12, `IE_FADE60=0` = off): the fader 0xB53B74 steps once per update, so every
# fade (field events, story scene changes) ran 2x where the gate is open. TFADE (below) and AFADE (the adventure
# manager's copy of the method, 0xB924A4) skip it on odd VBlank counts while the engine delta is 1.
FADE60 = os.environ.get("IE_FADE60", "1") == "1"
VT_TITLE1 = 0xC3359C            # iz1_CMainTitleScreenInit
if FADE60:
    # defined before TFADE: TFADE's non-title path branches into this cave (@@AFADE@@); its first 4 instructions stamp ADVVB and TFADE enters after them
    HOOKS["AFADE"] = (0xB924B4, 0xEBFF05AE, "bl", f"""
        ldr ip, =0x002B3AFC             @ stamp ADVVB (VM30 runs at 30 only in the adventure phase)
        ldr r1, [ip]
        ldr ip, =0x{FLAG + 0x30:X}
        str r1, [ip]
        ldr ip, =0x{DELTA:X}
        ldr r1, [ip]
        cmp r1, #1
        bne fade
        ldr ip, =0x002B3AFC             @ VBlank count
        ldr r1, [ip]
        tst r1, #1
        bxne lr
    fade:
        b 0xB53B74
        .ltorg""")

# Event script VM at 30 Hz (session 12, `IE_VM30=0` = off; IE2 twin in ie2_match.py). The VM's per-update function
# 0xB4B268 copies the engine delta to [ctx+0x174] (every wait command subtracts it) and walks the command list. Waits
# were real time, but each command that yields costs one update, so story scripts ran ahead at 60. Hook on its
# `ldr r0, =0x08609B80`: while the delta is 1, an update less than 2 VBlanks after the last one that ran the VM
# (VML; session 13, was "odd VBlanks", which stalled IE2's special moves) returns 1 ("still running", the function's exit 0xB4B368)
# without stepping, even ones run with delta 2 (VMD feeds the original `ldr r0, [r0]`).
VM30 = os.environ.get("IE_VM30", "1") == "1"
VMD = FLAG + 0x2C
ADVVB = FLAG + 0x30           # VBlank count of the last adventure-phase update (stamped by AFADE)
if VM30:
    HOOKS["VM30"] = (0xB4B27C, 0xE59F00E8, "bl", f"""
        ldr r0, =0x{DELTA:X}
        ldr r0, [r0]
        cmp r0, #1
        bne store
        ldr ip, =0x002B3AFC             @ VBlank count (r1, r2 are dead here and at the exit)
        ldr r1, [ip]
        ldr ip, ={ADVVB:#x}             @ VBlank of the last adventure-phase update (AFADE)
        ldr r2, [ip]
        sub r2, r1, r2
        cmp r2, #3
        bhi store                       @ not in the adventure phase (a match): delta 1 as before
        tst r1, #1
        movne r0, #1
        bne 0xB4B368                     @ the function's exit (cave and VM are in the same CRO)
        mov r0, #2
    store:
        ldr ip, ={VMD:#x}
        str r0, [ip]
        mov r0, ip
        bx lr
        .ltorg""")

if TITLE60:
    HOOKS["TITLE"] = (0xAC6360, 0xE3510000, "b", f"""
        cmp r1, #0
        bne done                        @ only on the main-screen call (r1 = 0), once per update
        ldr r2, [r0, #0x2C]
        cmp r2, #0
        beq done
        ldr r3, [r2]
        ldr ip, =0x{VT_TITLE1:X}
        cmp r3, ip
        bne done
        ldrb r3, [r2, #0xC]             @ title state
        cmp r3, #5                      @ fade-out to the next screen: per-update fader, stays at 30
        beq done
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        cmp r1, #1                      @ the last frame went through the gate at 60
        ldr r1, [ip, #0x20]
        eoreq r1, r1, #1
        movne r1, #1
        str r1, [ip, #0x20]             @ HPAR: 0 on every other update at 60 (TFADE)
    open:
        mov r3, #2
        str r3, [ip]
        mov r1, #0                      @ main-screen call
    done:
        cmp r1, #0                      @ moved instruction
        b 0xAC6364
        .ltorg""")
    # Screen fader step 0xB53B74 (one step per update), called from the base phase manager's method 0xAC6310
    # (main loop, after the dispatcher): skipped on every other update while the title has the gate open.
    # Screen fader step 0xB53B74 (one step per update), called from the base phase manager's method 0xAC6310
    # (main loop, after the dispatcher): skipped on every other update (HPAR 0) while the title has the gate open.
    # The same updates undo the idle countdown to the attract demo ([screen+0x28] in state 4, -1 per update; it
    # leaves state 4 on the update it reaches 0).
    HOOKS["TFADE"] = (0xAC6320, 0xEB023613, "bl", f"""
        ldr ip, =0x{FLAG:X}
        ldr r1, [ip]
        cmp r1, #2
        bne go
        ldr r1, [r4, #0x2C]
        cmp r1, #0
        beq go
        ldr r2, [r1]
        ldr r3, =0x{VT_TITLE1:X}
        cmp r2, r3
        bne go
        ldr r2, [ip, #0x20]
        cmp r2, #0
        bne fade                        @ title: HPAR alone decides
        ldrb r2, [r1, #0xC]
        cmp r2, #4
        cmpeq r5, #0                    @ called once per screen (r5): undo once
        ldreq r2, [r1, #0x28]
        addeq r2, r2, #1
        streq r2, [r1, #0x28]
        bx lr
    go:
        {"b @@AFADE@@+16" if FADE60 else ""}   @ past the ADVVB stamp: not an adventure update
    fade:
        b 0xB53B74
        .ltorg""")
    HOOKS["TDT"] = (0xB04EFC, 0x1D9F8AB0, "blne", f"""
        ldr ip, =0x{DELTA:X}
        ldr ip, [ip]
        cmp ip, #1
        vldreq s16, half
        vldrne s16, one
        movs ip, #1                     @ back to NE (called only on NE, the caller branches on it next)
        bx lr
    one:
        .word 0x3F800000
    half:
        .word 0x3F000000
        .ltorg""")

# IE1 play-phase dialogs (session 11, PRE60, off by default, `IE_PRE60=1` = on): the field dialog before a match or a duel runs
# with the play manager's main screen iz1_CMainPlayScreenEventDummy (vtable 0xC34AE8) and no sub screen; its text
# and field paces by the engine delta (gate forced open on enc.st: every bottom image at the original VBlank). The
# play manager's update 0xAEFC28 calls the generic dispatcher at 0xAEFC30: the gate opens there for that screen.
# What follows (CMainPlayScreen + CSubPlayScreenPlayerIntro: the "Condicion para ganar" panel, the DUELO banner,
# then CSubPlayScreenActionMini) steps per update (2x with the gate open) and stays at 30.
# OFF by default: on enc.st it gives 60 swaps but not one new image (static field, text revealed in steps), and
# it would open the gate in dialogs during a match too (match process DEC/steps follow FLAG), untested there.
PRE60 = os.environ.get("IE_PRE60", "0") == "1"
VT_EVDUMMY1 = 0xC34AE8
if PRE60:
    HOOKS["PRE"] = (0xAEFC30, 0xEBFF59CA, "bl", f"""
        cmp r1, #0
        bne 0xAC6360
        ldr r2, [r0, #0x2C]
        ldr r3, [r0, #0x30]
        cmp r2, #0
        cmpne r3, #0
        bne 0xAC6360                    @ a sub screen: not the dialog
        cmp r2, #0
        beq 0xAC6360
        ldr r2, [r2]
        ldr r3, =0x{VT_EVDUMMY1:X}
        cmp r2, r3
        bne 0xAC6360
        ldr ip, =0x{FLAG:X}
        mov r2, #2
        str r2, [ip]
        b 0xAC6360
        .ltorg""")


# plain word patches: address: (original, new)
WORDS = {
    0xC18BE4: (0x8A00003D, 0xEA00003D),  # ina_main1 main loop: allow delta = 1
    0xAD87FC: (0xE1560000, 0xE15600C0),  # field walk: cmp r6, r0       -> cmp r6, r0, asr #1
    0xAD8800: (0xC1A06000, 0xC1A060C0),  # field walk: movgt r6, r0     -> movgt r6, r0, asr #1
    # Actor move check (IE2 0xAE3350, here 0xB4D440..): a colliding (sliding) step shorter than [field+0x14] counts as
    # "stuck" and a scripted walk ends at once (event walkers stay put, then the script hides them). Steps are 1 at
    # 60, so the step length is doubled before the compares (session 12, ie2_field.py has the IE2 pair).
    0xB4D5C8: (0xE35B0000, 0xE1A00080),  # cmp fp, #0  -> lsl r0, r0, #1
    0xB4D5CC: (0xE320F000, 0xE35B0000),  # nop         -> cmp fp, #0
}
if INTERP120:
    # A character's hop in a scene (height [obj+0x30] by the field's steps): with 0 steps the engine asks "height 0?" and ends
    # the hop. A draw-only pass has 0 steps, so every hop ended before it left the ground: now 0 steps does nothing.
    # Same code in IE2 (0xA32914, ie2_match) and IE3 (0x969FEC, ie3).
    WORDS[0xAC9A7C] = (0x9A00000B, 0x9A000012)      # bls 0xAC9AB0 -> bls 0xAC9ACC
    WORDS[0xB9392C] = (0xE3500000, 0xE3700001)      # encounter dice: the timer (even) fires at -2; steps of 1 fired it at -1, every 61 instead of 62
if M30:     # FADE_WORDS: the fade's rectangle in code.bin (both games) takes levels with a fraction, see FADEW
    WORDS.update({
        0x1597D8: (0xE1D000B4, 0xE0411005),  # level of a layer: (level, 4 bits of fraction), returned not 0 as before
        0x1597DC: (0xE0411005, 0xE3510080),
        0x1597E0: (0xE3510080, 0xE1D010B4),
        0x1597E4: (0x12600000, 0x12611000),
        0x1597E8: (0xE5840000, 0xE1A01E61),
        0x1597EC: (0xE3A00001, 0xE5841000),
        0x159BF0: (0xE1D000B4, 0xE0411005),
        0x159BF4: (0xE0411005, 0xE3510080),
        0x159BF8: (0xE3510080, 0xE1D010B4),
        0x159BFC: (0x12600000, 0x12611000),
        0x159C00: (0xE5840000, 0xE1A01E61),
        0x159C04: (0xE3A00001, 0xE5841000),
        0x1A0AA0: (0xE320F000, 0xEBFEE459),  # level of the screen, the same
        0x1A0AA4: (0xEBFEE458, 0xE1A00E60),
        0x1A0ABC: (0xE320F000, 0xEBFEE34C),
        0x1A0AC0: (0xEBFEE34B, 0xE1A00E60),
        0x1A0AE4: (0xE3500000, 0xE1B00E60),  # an override
        0x1A0B50: (0xB2600000, 0xB260000F),  # -(16 I + n) with n counted from 15
        0x1A0BF0: (0x3D800000, 0x3B800000),  # 1/16 -> 1/256
    })
if MENU60:
    # D-pad/button auto-repeat in the main loop (0xC17EC8, one halfword per button at 0x8645578): +1 per update,
    # repeat when > 16 then back to 14 (first repeat 17 updates after the press, then every 4). Made real-time:
    # + engine delta (2 per update at 30, 1 per VBlank at 60; capped at 3 so a long load does not fire a repeat at
    # once), press sets it, repeat when > 33, then back to 26 + delta. Same VBlanks as the original at both rates
    # (measured: first repeat 34 VBlanks after the press, then every 8). The loop's 0xFFFF mask (sb) is not needed
    # (16 buttons, r0 is reloaded after the loop), which frees a word for the cap.
    WORDS.update({
        0xC17EBC: (0xE3A0B00E, 0xE5175008),  # mov fp, #0xe   -> ldr r5, [r7, #-8] (delta 0x8609B80)
        0xC17EC0: (0xE0609800, 0xE6E25015),  # rsb sb, r0, r0, lsl #16 -> usat r5, #2, r5 (cap 3)
        0xC17EC4: (0xE1A05000, 0xE285B01A),  # mov r5, r0 (1) -> add fp, r5, #26 (value after a repeat)
        0xC17F18: (0xE0090080, 0xE1A00080),  # and r0, sb, r0, lsl #1 -> lsl r0, r0, #1
        0xC17EE0: (0xE35E0010, 0xE35E0021),  # cmp lr, #0x10  -> #0x21
        0xC17EF0: (0x928EE001, 0x908EE005),  # addls lr, lr, #1 -> addls lr, lr, r5
    })

# Hexagon game selector (ina_menu.cro, session 11, HEX60, `IE_HEX60=0` turns it off). Everything that moves there
# runs from the code.bin scene update 0x1763DC (only the hexagon menu runs it): [vt+0x50] (ina_menu's per-state
# code), the script VM 0x21BB48 (the menu logic: waits [ctx+0x25C] and script variables count updates), 0x108374,
# the layout animation step 0x1633AC (frame += dt / 60 * 60 with dt = 1.0, a constant) and 0x14DD40.
# Patch: the scene update opens the gate (FLAG = 2) and the script VM runs on one update per 2 VBlanks (HPAR, like
# DEC in matches: always at 30), and the layout animations step by dt 0.5 on 60 Hz updates. While the game loads
# what was picked, it runs the frame at 60 by itself (frame mode [0x2DB420] = 0x402 skips both VSync waits, the gate
# included, so FLAG is still 2 at the next update): then everything runs as in the original (script every update,
# dt 1.0). Room: 0x1633AC walks its two layout lists with two copies of one loop, rewritten in place as one loop;
# the cave sits in the freed words.
HEX60 = os.environ.get("IE_HEX60", "1") == "1"
HPAR = FLAG + 0x20              # hexagon menu: 1 on updates that run the script VM (always at 30, every other one at 60)
HSTEP = FLAG + 0x24             # hexagon menu: FLAG - 1 as the scene update found it: 0 = this update runs at 60 through
                                # the gate (dt 0.5), -1 = at 30, 1 = the game's own 60 (loading)
HNEXT = FLAG + 0x28             # hexagon menu: 1 = the next update skips the script VM, so its input read is skipped
                                # too (consumed by the input task, so a stale 1 costs at most one read after the menu)
HEX_LO, HEX_HI = 0x1633AC, 0x163480     # layout animation step (+ literal pool), single caller 0x176610
HEX_SRC = f"""
        push {{r4, r5, r6, r7, r8, sb, sl, lr}}
        mov r8, r0                      @ layout manager [0x2A1630]
        vpush {{d8}}
        bl 0x1BA31C
        ldr r0, =0x{FLAG:X}
        ldr r0, [r0, #0x24]             @ HSTEP
        cmp r0, #0
        moveq r1, #0x3F000000           @ dt 0.5 per 60 Hz update
        movne r1, #0x3F800000           @ dt 1.0 per 30 Hz update (the original constant)
        vmov s16, r1
        mov sb, #0x154                  @ the two lists: [mgr+0x154] (top), [mgr+0x158] (bottom)
    outer:
        ldr r6, [r8, sb]
        ldrd r4, r5, [r6, #4]
    inner:
        cmp r4, r5
        beq next
        ldr r7, [r4]
        cmp r7, #0
        ldrne r0, [r7, #8]
        cmpne r0, #0
        beq skip
        ldr r0, [r6]
        ldr r1, [r0]
        mov r0, r6
        blx r1
        add r1, r7, #0x1000
        strb r0, [r1, #0xB4]            @ [r7 + 0x10B4]
        vmov.f32 s0, s16
        ldr r0, [r4]
        bl 0x1B1818
    skip:
        add r4, r4, #4
        b inner
    next:
        add sb, sb, #4
        cmp sb, #0x15C
        bne outer
        vpop {{d8}}
        pop {{r4, r5, r6, r7, r8, sb, sl, pc}}
    hex:                                @ from the scene update (was `ldr r0, [r8]` before `bl 0x21BB48`)
        ldr ip, =0x{FLAG:X}
        ldr r0, [ip]
        subs r0, r0, #1                 @ Z: the last frame went through the gate at 60
        str r0, [ip, #0x24]             @ HSTEP
        ldr r1, [ip, #0x20]
        eoreq r1, r1, #1                @ at 60: run the script on every other update
        movne r1, #1                    @ at 30 (or the game's own 60): every update
        str r1, [ip, #0x20]             @ HPAR
        cmp r0, #1
        strne r1, [ip, #0x28]           @ HNEXT (not while the game runs at 60 by itself)
        mov r0, #2
        str r0, [ip]                    @ gate open
        cmp r1, #0                      @ Z set = skip the script VM on this update
        ldr r0, [r8]                    @ moved instruction
        bx lr
        .ltorg"""

# Input: the script sees presses as edges made by the input task (0x15D2A0 -> 0x1BB3EC, once per update: current
# 0x2DD1AC vs previous 0x2DD8D4). A press seen first on an update that skips the script was lost. On those updates
# the input read is skipped (state kept), so the next script update sees the edge against the state of the previous
# script update, as in the original. The cave sits in a block freed by packing the scene update 0x1763DC itself in
# place (compact.py, code.bin mode COMPACT_CRO=0; code.bin's first page 0x100000 must stay unpatched: emu3ds finds
# the page table by it).
SCENE = (0x1763DC, 0x17668C)
IN_SRC = f"""
        ldr ip, =0x{HNEXT:X}
        ldr r0, [ip]
        cmp r0, #0
        beq 0x1BB3EC                    @ normal input read (tail call)
        mov r0, #0
        str r0, [ip]                    @ consumed
        bx lr
        .ltorg"""


def hex_words():
    """HEX60 words {addr: (orig, new)}: 0x1633AC rewritten (one loop + cave), the scene update packed and hooked,
    the input skip."""
    from cdis import word
    import compact
    w = assemble(HEX_LO, HEX_SRC)
    assert max(w) < HEX_HI, f"HEX60: {len(w)} words for {(HEX_HI - HEX_LO) // 4}"
    # the cave label: everything before it assembles to the same words plus its own literal (=FLAG)
    hexcave = HEX_LO + 4 * (len(assemble(HEX_LO, HEX_SRC.split("    hex:")[0] + "        .ltorg")) - 1)
    assert w[hexcave] & 0xFFFFF000 == 0xE59FC000, "HEX60: cave label"
    out = {a: (word(a), w.get(a, 0xE320F000)) for a in range(HEX_LO, HEX_HI, 4)}
    C0 = compact.load(0)
    packed, free = C0.compact(*SCENE)
    new = {a: packed.get(a, (word(a), word(a)))[1] for a in range(*SCENE, 4)}
    # the script VM call after packing: `ldr r0, [r8]` + `bl 0x21BB48`
    site = [a for a in new if new[a] == 0xE5980000 and new[a + 4] == branch(0xEB000000, a + 4, 0x21BB48)]
    assert len(site) == 1, "HEX60: script VM call site"
    a = site[0]
    new[a] = branch(0xEB000000, a, hexcave)                       # ldr r0, [r8] -> bl hex
    new[a + 4] = (new[a + 4] & 0x0FFFFFFF) | 0x10000000           # bl 0x21BB48 -> blne
    lo, hi = max(free, key=lambda b: b[1] - b[0])
    incave = assemble(lo, IN_SRC)
    assert max(incave) < hi, "HEX60: input cave"
    new.update(incave)
    for x, v in new.items():
        if v != word(x):
            out[x] = (word(x), v)
    out[0x15D2B4] = (word(0x15D2B4), branch(0xEB000000, 0x15D2B4, lo))          # bl 0x1BB3EC -> bl input cave
    return out


# Proportional Latin text (2026-12-15, `IE_TEXTW=0` = off; IE2 twins in ie2_match.py). The text layout function
# (IE1 0xAB7D24, method +8 of the text manager vtable) places one glyph per character with advance sl. When the font
# has a fixed pitch sb > 0 (the duel panel's team-name boxes and "Condicion para ganar" text, other boxes), every
# character takes sb (10) even if its glyph is 2-7 wide: made for full-width Japanese, it spreads the translation's
# Latin text out and wraps or cuts long names. The fan translation's own variable width only runs for callers that
# pass r2 = -1/-2 (an argument the original ignores), so these callers were left fixed. TEXTW, on `movgt sl, sb`:
# for single-byte characters and the translation's two-byte Latin glyphs (lead byte < 0x88), the advance becomes the
# glyph width (r0, from 0xA897E0) + 1 with font 0 ([mgr+0x24]), width/2 + 1 with the small font 1 (drawn smaller,
# same width units), capped at sb. Digits, '/' and ':' keep the fixed pitch (number columns).
# NAMEK: the duel panel's two team names (IE1 calls 0xBB5E50 / 0xBB5EF8) are drawn with the small font 1 instead of
# font 0, so a long name ("Los Virtuosos del Gol") fits its box: the cave sets [mgr+0x24] = 1 (font) and
# [mgr+0x28] = 10 (pitch override, so TEXTW spaces it) around the call and restores both (set once, never rewritten).
TEXTW = os.environ.get("IE_TEXTW", "1") == "1"
NAMEK_SAVE = FLAG + 0x40       # NAMEK: manager's font, caller's lr, manager, manager's pitch


def textw_src(site, done):
    """Cave for the `movgt sl, sb` at site (flags from `cmp sb, #0`): site + 8 = the variable-width path."""
    return f"""
        ble 0x{site + 8:X}
        mov sl, sb
        ldrb r1, [r4]                   @ current character (r1 is reloaded after the join)
        cmp r1, #0x88
        bhs 0x{done:X}
        sub r1, r1, #0x2F
        cmp r1, #0x0C                   @ '/', '0'-'9', ':' keep the fixed pitch
        blo 0x{done:X}
        ldr r1, [r5, #0x24]             @ font
        cmp r1, #1
        addne sl, r0, #1                @ font 0: glyph width + 1
        asreq sl, r0, #1
        addeq sl, sl, #1                @ font 1: width / 2 + 1
        cmp sl, sb
        movgt sl, sb
        b 0x{done:X}"""


# Called (bl) in place of a `vcvt.s32.f32 s0, s0` of the layout's slot-relative draw position: round toward minus
# infinity (FPSCR RMode for one vcvtr, then restored); r0 is free at both sites. See ie2_match HOOKS["FLOOR"].
FLOOR_SRC = """
        vmrs r0, fpscr
        push {r0}
        bic r0, r0, #0xC00000
        orr r0, r0, #0x800000           @ RMode 10: toward minus infinity
        vmsr fpscr, r0
        vcvtr.s32.f32 s0, s0
        pop {r0}
        vmsr fpscr, r0
        bx lr"""


def ligw_src(width_path, cell_path):
    """Cave at the layout's `ldr r3, =0x264094; b <v3.2 cell path>` for codes >= 0x88: small-font text outside
    v3.2's -1 marker and text mode 1 takes the width path instead (see ie2_match HOOKS["LIGW"])."""
    return f"""
        ldr r1, [sp, #0xA4]
        cmn r1, #1
        beq 1f
        ldrb r1, [r5, #0x24]
        cmp r1, #1                      @ small font only
        bne 1f
        ldr r1, =0x2A16D8
        ldr r1, [r1]
        ldr r3, =0xFFF11088
        sub r1, r1, r3
        ldr r1, [r1]
        cmp r1, #1                      @ v3.2 text mode 1: as before
        bne 0x{width_path:X}            @ width path, r0 = glyph width
    1:  ldr r3, =0x264094
        b 0x{cell_path:X}
        .ltorg"""


def namek_src(r1, panel=None):
    """Cave called (bl) in place of `blx ip` (ip = layout method, r0 = text manager, r1 = r1 literal of the site).
    panel (IE2): address of a word set to 1 during the call (ie2_match PANEL)."""
    on = f"ldr r1, =0x{panel:X}; mov lr, #1; str lr, [r1]" if panel else ""
    off = f"ldr r2, =0x{panel:X}; mov r3, #0; str r3, [r2]" if panel else ""
    return f"""
        ldr r1, =0x{NAMEK_SAVE:X}
        str lr, [r1, #4]
        str r0, [r1, #8]
        ldr lr, [r0, #0x24]
        str lr, [r1]
        ldr lr, [r0, #0x28]
        str lr, [r1, #0xC]
        mov lr, #1
        str lr, [r0, #0x24]             @ small font
        mov lr, #10
        str lr, [r0, #0x28]             @ pitch 10 (IE1 callers set it, IE2's leave 0): TEXTW sets the advance
        {on}
        ldr r1, =0x{r1:X}
        blx ip                          @ stack arguments untouched
        ldr r1, =0x{NAMEK_SAVE:X}
        ldr r2, [r1, #8]
        ldr r3, [r1]
        str r3, [r2, #0x24]             @ font back
        ldr r3, [r1, #0xC]
        str r3, [r2, #0x28]             @ pitch back
        {off}
        ldr pc, [r1, #4]
        .ltorg"""


if TEXTW:
    HOOKS["TEXTW"] = (0xAB834C, 0xC1A0A009, "b", textw_src(0xAB834C, 0xAB8438))
    HOOKS["NAMEK"] = (0xBB5E50, 0xE12FFF3C, "bl", namek_src(0xC24E98))
    ENTRIES["NAMEK2"] = (0xBB5EF8, 0xE12FFF3C, "bl", "NAMEK", 0)
    HOOKS["FLOOR"] = (0xAB856C, 0xEEBD0AC0, "bl", FLOOR_SRC)          # status screen, see ie2_match FLOOR/LIGW
    ENTRIES["FLOOR2"] = (0xAB8584, 0xEEBD0AC0, "bl", "FLOOR", 0)
    # HOOKS["LIGW"] = (0xAB8430, 0xE51F3250, "b", ligw_src(0xAB8360, 0xC20ED8))   # tried in IE2, off (see there)


# Fine mode (FINE120): the VBlank count 0x2B3AFC counts 120 Hz VBlanks while HALF, so the fader (AFADE) and the
# script VM (VM30), which skip odd counts to step once per 2 VBlanks at 60, step once per 4 counts instead (MASK).
if FINE120:
    # VM30: ip still points at ADVVB there, so MASK is one load away (no literal: the cave must fit its 0x60 block)
    for _name, _load in (("AFADE", f"        ldr ip, =0x{D2 + 0x10:X}\n        ldr ip, [ip]\n        tst r1, ip\n"),
                         ("VM30", f"        ldr r2, [ip, #0x{D2 + 0x10 - ADVVB:X}]\n        tst r1, r2\n")):
        _a, _o, _how, _src = HOOKS[_name]
        assert _src.count("        tst r1, #1\n") == 1
        _src = _src.replace("        tst r1, #1\n", _load)
        # D2 is 0, 1, 0, 1 while HALF and its 1s fall on counts of one parity: the 30 Hz step must not need delta 1
        # (it never passed `tst`, the 0 updates stepped with no time and story scripts stalled). Delta 0 or 1 -> the
        # count rule. (At 60 the only 0 is the one after a load.)
        _cmp = {"AFADE": ("        cmp r1, #1\n        bne fade\n", "        cmp r1, #1\n        bhi fade\n"),
                "VM30": ("        cmp r0, #1\n        bne store\n", "        cmp r0, #1\n        bhi store\n")}[_name]
        assert _src.count(_cmp[0]) == 1
        _src = _src.replace(*_cmp)
        HOOKS[_name] = (_a, _o, _how, _src)
    # TDT (sub-screen layout dt, 0.5 per update at 60): 0.25 per update while HALF (it saw 1.0/0.5 alternately)
    if "TDT" in HOOKS:
        _a, _o, _how, _src = HOOKS["TDT"]
        _old = "        ldr ip, =0x{:X}\n        ldr ip, [ip]\n        cmp ip, #1\n".format(DELTA)
        assert _src.count(_old) == 1
        _src = _src.replace(_old, f"""        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]
        cmp ip, #0
        vldrne s16, quarter
        bne out
""" + _old).replace("        movs ip, #1", "    out:\n        movs ip, #1").replace(
            "    half:\n", "    quarter:\n        .word 0x3E800000\n    half:\n")
        HOOKS["TDT"] = (_a, _o, _how, _src)


# INTERP120: on S passes (delta 0 while HALF) the fader (AFADE), the script VM (VM30) and the layout dt (TDT) do not
# step. On L passes (delta 1) the VBlank count 0x2B3AFC has one parity at 120 (it counts 120 Hz VBlanks, L is every
# other one), so the 30 Hz step tests bit 1 instead of bit 0 (MASK 2; 1 at 60). At 60 nothing changes.
if INTERP120:
    def _before(name, new_name, new):
        items = list(HOOKS.items())
        HOOKS.clear()
        for k, v in items:
            if k == name:
                HOOKS[new_name] = new
            HOOKS[k] = v
    if "AFADE" in HOOKS:
        _a, _o, _how, _src = HOOKS["AFADE"]
        _old = "        cmp r1, #1\n        bne fade\n"
        assert _src.count(_old) == 1
        _src = _src.replace(_old, "        cmp r1, #1\n        bne @@AF0@@\n")
        _old = "        tst r1, #1\n"
        assert _src.count(_old) == 1
        _src = _src.replace(_old, f"        ldr ip, =0x{D2 + 0x10:X}\n        ldr ip, [ip]                    @ MASK\n        tst r1, ip\n")
        HOOKS["AFADE"] = (_a, _o, _how, _src)
        # delta != 1 (AFADE has no room): delta 0 on an S pass (HALF) does not step, else the fader steps as before
        _before("AFADE", "AF0", (None, None, None, f"""
        cmp r1, #0
        bne 0xB53B74
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF
        cmp ip, #0
        bxne lr
        b 0xB53B74
        .ltorg"""))
    if "VM30" in HOOKS:
        _a, _o, _how, _src = HOOKS["VM30"]
        _old = "        cmp r0, #1\n        bne store\n"
        assert _src.count(_old) == 1
        _src = _src.replace(_old, "        cmp r0, #1\n        bne @@VM0@@\n")
        _old = "        tst r1, #1\n"
        assert _src.count(_old) == 1
        _src = _src.replace(_old, f"        ldr r2, [ip, #0x{D2 + 0x10 - ADVVB:X}]  @ MASK\n        tst r1, r2\n")
        # delta != 1 (VM30 has no room): delta 0 on an S pass (HALF) returns "still running" without a step,
        # else VM30's `store` as before
        _vm0 = (None, None, None, f"""
        cmp r0, #0
        bne store
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF
        cmp ip, #0
        movne r0, #1
        bne 0xB4B368
    store:
        ldr ip, =0x{VMD:X}
        str r0, [ip]
        mov r0, ip
        bx lr
        .ltorg""")
        HOOKS["VM30"] = (_a, _o, _how, _src)
        _before("VM30", "VM0", _vm0)
    if "TDT" in HOOKS:
        _a, _o, _how, _src = HOOKS["TDT"]
        _old = "        ldr ip, =0x{:X}\n        ldr ip, [ip]\n        cmp ip, #1\n".format(DELTA)
        assert _src.count(_old) == 1
        _src = _src.replace(_old, _old + f"""        bhs 1f
        ldr ip, =0x{D2 + 0xC:X}
        ldr ip, [ip]                    @ HALF: S pass, dt 0
        cmp ip, #0
        vldrne s16, zero
        bne out
        cmp ip, #1                      @ (ip = 0: NE, dt 1.0 as before)
    1:
""").replace("        movs ip, #1", "    out:\n        movs ip, #1").replace(
            "    half:\n", "    zero:\n        .word 0\n    half:\n")
        HOOKS["TDT"] = (_a, _o, _how, _src)
    # the caves above take the blocks the 60 fps caves need when placed first: place these last (in dependency order)
    for _k in ["HMID", "HPIT", "HEX", "HEY", "HGX", "HGY", "FRAY", "FRAX", "FRBY", "FRBX", "WSPR", "WSPB", "HBB", "HMOD", "MARK",
               "MLOG2", "MLOGL", "MLOGS", "MLOG", "BLINK", "RIPD", "RIPF",
               "LSCR", "LTIP2", "LTIP", "LSTART", "RIPR", "CNTA", "CNTB"]:
        if _k in HOOKS:
            HOOKS[_k] = HOOKS.pop(_k)
    for _k in ["FADEW", "ICOPY", "RESTN", "RESTI", "LERP", "MIDE", "MIDC", "MIDS", "MIDB", "MID", "FIELDI", "INPUTI", "SIZE", "EYE", "ANIM2", "ANIM", "SLIDE", "EV120B", "EV120", "D2E", "D2N", "D2M", "D2C", "D2B", "D2"]:
        if _k in HOOKS:
            HOOKS[_k] = HOOKS.pop(_k)

OPS = {"bl": 0xEB000000, "b": 0xEA000000}
OPS.update({"bl" + c: (i << 28) | 0x0B000000 for i, c in enumerate("eq ne cs cc mi pl vs vc hi ls ge lt gt le".split())})


_BLOCKS = []

# The way into a duel or a match (M30, `IE_INTRO120=0` = off): the panel "Condicion para ganar", the banner with the portraits and the
# buttons before the kick-off (main screens iz1_CMainPlayScreen, vtables 0xC34F04 / 0xC346BC) step once per update. They
# keep one update per 1/30 s and ask for a picture every 1/120 s; the ones in between are draw-only.
INTRO120 = M30 and os.environ.get("IE_INTRO120", "1") == "1"
if INTRO120:
    HOOKS["INTM"] = (None, None, None, f"""
        push {{r4, lr}}
        ldr ip, =0x{FLAG:X}
        mov r2, #2
        str r2, [ip]
        cmp ip, ip                      @ eq: nothing of the pitch is shown half way
        b @@MARK@@
        .ltorg""")
    # The 2D layer manager 0x8614AF0 (48 elements of 0x48 at +0x24: screen +0, group +1, visible +5) steps in whole tiles (10 px) or
    # more per update. Its elements are drawn from objects of 0x10B8 bytes, x, y (floats, px) at +0xFEC: every picture shows
    # them on the way from the last update to this one (KF). BAN_AT keeps the true places, put back before each update
    # unless the game has put the element somewhere else meanwhile (the commands of a duel change on a touch, outside the update).
    # BAN1: one axis. r0 = true place, r1 = place to start from (floats), r3 = limit -> r0 = place to show.
    HOOKS["BAN1"] = (None, None, None, f"""
        vmov s0, r1
        vmov s1, r0
        vsub.f32 s2, s1, s0
        vcvt.s32.f32 s3, s2
        vmov r1, s3
        cmp r1, #0
        rsblt r1, r1, #0
        cmp r1, #480                    @ a strip that comes in again on the other side (640 px)
        ble 1f
        cmp r3, #160
        bxne lr
        rsb r1, r1, #640
        vcmp.f32 s2, #0
        vmrs apsr_nzcv, fpscr
        ldr ip, =0x44200000
        vmov s3, ip
        vsubgt.f32 s2, s2, s3
        vaddlt.f32 s2, s2, s3
    1:  cmp r1, r3
        bxgt lr                         @ a jump: where it is now
        vmla.f32 s0, s2, s15
        vmov r0, s0
        bx lr
        .ltorg""")
    # BANE: one element; r2 = its object + 0xFE0, r5 = true place kept, r10 = 1 on an update
    HOOKS["BANE"] = (None, None, None, f"""
        push {{lr}}
        ldr r0, [r2, #0xC]
        ldr r1, [r2, #0x10]
        ldm r5, {{r4, lr}}
        cmp r10, #0
        stmne r5, {{r0, r1}}
        cmp r4, #0x80000000             @ not there on the last update
        beq 4f
        cmp r10, #0
        movne r3, r4                    @ update: from the last true place, or else from the one shown last
        moveq r3, r0
        moveq r0, r4
        movne r4, lr
        moveq r4, r1
        moveq r1, lr
        push {{r1}}
        mov r1, r3
        mov r3, #160
        bl @@BAN1@@
        str r0, [r2, #0xC]
        pop {{r0}}
        mov r1, r4
        mov r3, #64
        bl @@BAN1@@
        str r0, [r2, #0x10]
    4:  ldr r0, [r2, #0xC]
        ldr r1, [r2, #0x10]
        add ip, r5, #0x{BAN_SHOWN - BAN_AT - 8:X}
        stm ip, {{r0, r1}}              @ what is shown
        pop {{pc}}
        .ltorg""")
    # BAN: r0 = 0 before the screens' updates, 1 after them
    HOOKS["BANL"] = (None, None, None, f"""
    1:  ldrb r2, [r6]
        cmp r2, #1
        bhi 4f
        add r2, r8, r2, lsl #4
        ldr r2, [r2, #0x400]
        cmp r2, #0
        beq 4f
        add r2, r2, fp
        add r2, r2, #0xFE0
        ldr r0, [sp]                    @ 0 = before
        cmp r0, #0
        beq 2f
        ldrb r0, [r6, #1]
        ldrb r1, [r6, #5]
        cmp r0, #0
        cmpne r1, #0
        beq 4f
        bl @@BANE@@
        b 3f
    2:  ldm r5, {{r0, r1}}
        cmp r0, #0x80000000
        beq 3f
        ldr r3, [r5, #0x{BAN_SHOWN - BAN_AT - 8:X}]
        ldr r4, [r5, #0x{BAN_SHOWN - BAN_AT - 4:X}]
        ldr ip, [r2, #0xC]
        cmp ip, r3
        ldreq ip, [r2, #0x10]
        cmpeq ip, r4
        bne 4f                          @ the game placed it anew since it was shown (another button): that is its place
        cmp r10, #0
        cmpeq r9, #1
        beq 3f
        str r0, [r2, #0xC]
        str r1, [r2, #0x10]
        cmp r9, #0
        bne 3f
    4:  mov r0, #0x80000000             @ no place known (or BAN did not run for a while)
        str r0, [r5]
    3:  add r5, r5, #8
        add r6, r6, #0x48
        add fp, fp, #0x1000
        add fp, fp, #0xB8
        subs r7, r7, #1
        bne 1b
        pop {{r0, r4, r5, r6, r7, r8, r9, r10, fp, pc}}
        .ltorg""")
    HOOKS["BAN"] = (None, None, None, f"""
        push {{r0, r4, r5, r6, r7, r8, r9, r10, fp, lr}}
        ldr r5, =0x{BAN_AT:X}
        ldr r1, =0x2B3AFC
        ldr r1, [r1]                    @ VBlanks
        ldr r2, [r5]
        str r1, [r5], #8
        sub r2, r1, r2
        cmp r2, #12
        movhi r9, #0                    @ first pass in a while: forget the places
        movls r9, #1
        ldr r10, =0x08609B80
        ldr r10, [r10]                  @ engine delta: 0 = draw-only
        ldr r2, =0x{D2:X}
        ldr r1, [r2, #0xC]              @ HALF
        ldr r2, [r2, #0x{KF - D2:X}]
        cmp r1, #0
        cmpne r2, #0
        moveq r2, #0x1000
        vmov s15, r2
        vcvt.f32.s32 s15, s15
        ldr r2, =0x39800000             @ 1 / 4096
        vmov s14, r2
        vmul.f32 s15, s15, s14
        ldr r6, =0x08614B14
        ldr r8, =0x2A1548
        ldr r8, [r8]
        mov r7, #48
        mov fp, #0
        b @@BANL@@
        .ltorg""")
    # Portraits are not drawn from those objects but from the element's tile (x, y in DS pixels, r2 and r0 here): the same way added.
    HOOKS["BANT"] = (0xB4E75C, 0xE1A03000, "bl", f"""
        push {{r1, lr}}
        mov r3, r0                      @ moved
        ldr ip, =0x{BAN_AT:X}
        ldr r0, [ip], #8
        ldr r1, =0x2B3AFC
        ldr r1, [r1]
        sub r1, r1, r0
        cmp r1, #12
        pophi {{r1, pc}}                 @ BAN is not running
        add ip, ip, r6, lsl #3
        ldr r0, [ip]
        cmp r0, #0x80000000
        popeq {{r1, pc}}
        vldr s0, [ip]
        vldr s1, [ip, #4]
        ldr ip, =0x2A1548
        ldr ip, [ip]
        ldrb r1, [r5]
        add ip, ip, r1, lsl #4
        ldr ip, [ip, #0x400]
        cmp ip, #0
        popeq {{r1, pc}}
        ldr r1, =0x10B8
        mla ip, r1, r6, ip
        add ip, ip, #0xFE0
        vldr s2, [ip, #0xC]
        vldr s3, [ip, #0x10]
        vsub.f32 s0, s2, s0
        vsub.f32 s1, s3, s1
        ldr r1, =0x3F4CCCCD             @ 0.8: a DS pixel is 1.25 px
        vmov s4, r1
        vmul.f32 s0, s0, s4
        vmul.f32 s1, s1, s4
        vcvtr.s32.f32 s0, s0
        vcvtr.s32.f32 s1, s1
        vmov r1, s0
        add r2, r2, r1
        vmov r1, s1
        sub r3, r3, r1
        pop {{r1, pc}}
        .ltorg""")
    # The dialog before (iz1_CMainPlayScreenEventDummy) is the field with its own pacing by the delta: only the refresh is
    # asked for, as FIELDI does (skipping its updates instead made the match go past the players' presentation).
    INTRODLG = os.environ.get("IE_INTRODLG", "1") != "0"
    if INTRODLG:
        HOOKS["INTD"] = (None, None, None, f"""
        ldr r3, [r0, #0x30]
        cmp r3, #0
        bxne lr                         @ a sub screen: not the dialog
        ldr ip, =0x{FLAG:X}
        mov r3, #2
        str r3, [ip]
        mov r3, #4
        str r3, [ip, #0x{FINE - FLAG:X}]
        str r3, [ip, #0x{FINE + 8 - FLAG:X}]
        bx lr
        .ltorg""")
    MATCHW_CALL = "\n        bl @@MATCHW@@" if WIDEM else ""
    DLG = """
    3:  ldr r3, =0xC34AE8
        cmp r2, r3
        bleq @@INTD@@
        b 1b
""" if INTRODLG else ""
    # The pitch is on the bottom screen while the main one is CMainPlayScreenAction (play, duels, prompts) or Formation (the look at
    # the teams, "Empezar"); with any other (3D scenes, line-ups, dialogs, results) it is not. Between two screens (null) the word waits.
    if WIDEM:
        HOOKS["MATCHW"] = (None, None, None, f"""
        ldr r2, [r0, #0x2C]
        cmp r2, #0
        bxeq lr
        ldr r2, [r2]
        ldr r3, =0xC339B4
        cmp r2, r3
        ldrne r3, =0xC346BC
        cmpne r2, r3
        ldr ip, =0x{VBL_COUNT:X}
        ldreq r3, [ip]
        orreq r3, r3, #1                @ (never 0 while it is on)
        movne r3, #0
        ldr ip, =0x{MATCHON:X}
        str r3, [ip]
        bx lr
        .ltorg""")
    HOOKS["INTRO"] = (0xAEFC30, 0xEBFF59CA, "bl", f"""
        push {{r0, r1, r4, lr}}{MATCHW_CALL}
        mov r4, #1                      @ update the screens
        ldr r2, [r0, #0x2C]             @ main screen
        cmp r2, #0
        beq 1f
        ldr r2, [r2]
        ldr r3, =0xC34F04
        cmp r2, r3
        ldrne r3, =0xC346BC
        cmpne r2, r3
        bne {"3f" if INTRODLG else "1f"}
        bl @@INTM@@
        ldr r2, =0x08609B80             @ engine delta
        ldr r2, [r2]
        ldr r3, =0x{D2 + 0xC:X}
        ldr r3, [r3]                    @ HALF
        cmp r2, #0
        cmpeq r3, #0
        movne r4, r2                    @ draw-only: 0
    1:  ldr r0, [sp, #4]
        cmp r0, #0
        bleq @@BAN@@
        ldm sp, {{r0, r1}}
        cmp r4, #0
        blne 0xAC6360
        ldr r0, [sp, #4]
        cmp r0, #0
        blne @@BAN@@
        pop {{r0, r1, r4, lr}}
        mov r0, #0
        bx lr
{DLG}
        .ltorg""")


# Animated sheets (M30, `IE_STEPS120=0` = off): the main loop itself steps two lists of them on every pass, by a constant 1.0 (code.bin
# 0x163F38 and 0x171790, both games): the lightning behind IE2's "VS" went 4x where the refresh is 120. Now by the time gone by: a
# quarter per picture at 120, half per update at 60. The hooks are on the CROs' jump stubs (`ldr pc, [pc, #-4]`), so every call goes.
STEPS120 = M30 and os.environ.get("IE_STEPS120", "1") == "1"
if STEPS120:
    HOOKS["STQ"] = (None, None, None, f"""
        ldr ip, =0x{WHOLE:X}
        ldr ip, [ip]
        cmp ip, #0
        movne r3, #4                    @ called once per update of the original
        bxne lr
        ldr ip, =0x{D2 + 0xC:X}         @ -> r3: quarters of a step (r0 stays)
        ldr ip, [ip]                    @ HALF: at 120
        cmp ip, #0
        movne r3, #1
        bxne lr
        ldr ip, =0x{DELTA:X}
        ldr ip, [ip]
        cmp ip, #1
        moveq r3, #2
        movne r3, #4
        bx lr
        .ltorg""")
    # r0 sheet: its step is the time of the pass, whatever the caller asks for (always 1.0). That does TDT's work too (the title): its
    # room is needed here.
    HOOKS.pop("TDT", None)
    HOOKS["STD"] = (0xA89F40, 0xE51FF004, "b", """
        push {r3, lr}
        bl @@STQ@@
        mov r3, r3, lsr #1              @ 1, 2, 4 quarters -> 0, 1, 2
        mov r3, r3, lsl #23
        add r3, r3, #0x3E800000         @ 0.25, 0.5, 1.0
        vmov s0, r3
        pop {r3, lr}
        b 0x1B1818
        .ltorg""")

    def whole_step(hook):
        """The banner call of the match process (once per update, DEC): its sheets take the whole step of the original."""
        a, o, how, src = hook
        i = src.rindex("        b 0x")
        fn = src[i:].split()[1]
        assert src[i:].split() == ["b", fn, ".ltorg"], src
        return a, o, how, src[:i] + f"""        push {{r4, lr}}
        ldr r4, =0x{WHOLE:X}
        str ip, [r4]                    @ DEC, not 0
        bl {fn}
        mov ip, #0
        str ip, [r4]
        pop {{r4, pc}}
        .ltorg"""
    HOOKS["R_B4DD38"] = whole_step(HOOKS["R_B4DD38"])
    HOOKS["STA"] = (0xA8AA80, 0xE51FF004, "b", f"""
        push {{r4, r5, r6, r7, r8, r9, r10, lr}}
        add r5, r0, #0x100
        add r5, r5, #4
        mov r8, #2
    1:  ldr r3, [r5, #4]
        ldr r9, [r5, #8]
        cmp r3, #0
        moveq r9, #0
        mov r10, #0
    2:  subs r9, r9, #1
        blt 3f
        ldr r7, [r5, #4]
        add r7, r7, r10
        add r10, r10, #0x1000
        add r10, r10, #0xB8
        ldr r3, [r7, #8]
        cmp r3, #0
        beq 2b
        ldr r3, [r5]
        ldr r1, [r3]
        mov r0, r5
        blx r1
        ldr r1, =0x10B4
        strb r0, [r1, r7]
        mov r0, r7
        bl @@STD@@
        b 2b
    3:  add r5, r5, #0x4300             @ (1 << 6) - 1 + (1 << 10), times 16
        add r5, r5, #0xF0
        subs r8, r8, #1
        bne 1b
        pop {{r4, r5, r6, r7, r8, r9, r10, pc}}
        .ltorg""")
    HOOKS["STB"] = (0xA8AA88, 0xE51FF004, "b", f"""
        push {{r4, lr}}
        bl @@STQ@@
        ldr ip, =0x{STEP_AT:X}
        ldr r1, [ip]
        add r1, r1, r3
        subs r3, r1, #4
        movge r1, r3
        str r1, [ip]
        pop {{r4, lr}}
        bxlt lr
        b 0x171790
        .ltorg""")
    # The same constant 1.0 where a screen steps its sheets itself: one element of the DS-like layer at a time (code.bin 0x16D774, from the
    # layer's drawing 0xB4DD38: the town chosen on the map of towns, the button chosen in a match), and the screens' own lists (0x1B1818).
    # Both are drawn on every pass, so what blinks went 4x at 120.
    HOOKS["STF"] = (None, None, None, """
        ldr ip, =0x10B8
        mla r4, ip, r3, r1
        ldr r1, [r4, #8]
        cmp r1, #0
        popeq {r4, pc}
        ldr r1, [r0]
        ldr r1, [r1]
        blx r1
        ldr r1, =0x10B4
        strb r0, [r1, r4]
        mov r0, r4
        pop {r4, lr}
        b @@STD@@
        .ltorg""")
    HOOKS["STE"] = (0xA8A3B8, 0xE51FF004, "b", """
        cmp r2, #1
        bxhi lr
        push {r4, lr}
        add r0, r0, r1, lsl #4
        add r0, r0, #0x3FC
        addeq r0, r0, #0x20             @ the second of the screen's two lists
        ldr r1, [r0, #4]
        cmp r1, #0
        ldrne r2, [r0, #8]
        cmpne r2, r3
        popls {r4, pc}
        b @@STF@@
        .ltorg""")


def cro_blocks():
    """Free blocks in ina_main1 made by compact.py (nops removed in place): [[lo, hi, func_lo, func_hi]],
    smallest first. Only caves hooked from ina_main1 go there (the CRO is mapped only while IE1 runs)."""
    if not _BLOCKS:
        import compact as C
        _BLOCKS.extend(C.free_blocks())
    return _BLOCKS


def layout():
    """-> (cave words {addr: word}, hooks {name: (addr, orig, new)}, compacted functions {(lo, hi)})"""
    caves, hooks, free, start = {}, {}, [[PAD, PAD_END]], {}
    used, taken = set(), set()
    pinned = ([a for a, *_ in HOOKS.values() if a is not None] + [a for a, *_ in ENTRIES.values()] + list(WORDS) + list(LIVE_WORDS) + (list(TOUCH_WORDS1) if WIDEM else []) + (list(WORLD_CULL1) if WIDE else [])
              + [a + 4 * i for a, o, _ in REWRITES.values() for i in range(len(o))])
    for name, (addr, orig, how, src) in HOOKS.items():
        for k, v in start.items():
            src = src.replace(f"@@{k}@@", f"0x{v:X}")
        words = None
        for area in free:
            words = assemble(area[0], src)
            if max(words) + 4 <= area[1]:
                at = area[0]
                area[0] = max(words) + 4
                break
            words = None
        if words is None and (addr is None or M1[0] <= addr < M1[1]):
            size = len(assemble(cro_blocks()[-1][0], src))      # a cave's size does not depend on its address
            for blk in cro_blocks():
                if blk[0] in taken or any(blk[2] <= x < blk[3] for x in pinned):
                    continue
                if 4 * size > blk[1] - blk[0]:
                    continue
                words = assemble(blk[0], src)
                if max(words) + 4 <= blk[1]:
                    at = blk[0]
                    taken.add(blk[0])
                    used.add((blk[2], blk[3]))
                    break
                words = None
        if words is None and INTERP120:         # over several blocks (only the 120 build needs it)
            avail = {(b[0], b[1]): b for b in cro_blocks() if b[1] - b[0] >= 24 and b[0] not in taken
                     and not any(b[2] <= x < b[3] for x in pinned)}
            got = split(src, avail)
            if not got:                         # last: also what is left at the end of the blocks taken
                for b in cro_blocks():
                    if b[0] in taken:
                        lo = max(w for w in caves if b[0] <= w < b[1]) + 4
                        if b[1] - lo >= 24:
                            avail[(lo, b[1])] = b
                got = split(src, avail)
            if got:
                words, at, blks = got
                for b in blks:
                    taken.add(b[0])
                    used.add((avail[b][2], avail[b][3]))
        if words is None:
            raise SystemExit(f"no room for cave {name}")
        caves.update(words)
        if addr is not None:                    # addr None: a cave reached only from other caves (@@name@@)
            hooks[name] = (addr, orig, branch(OPS[how], addr, at))
        start[name] = at
    for name, (addr, orig, how, cave, off) in ENTRIES.items():
        hooks[name] = (addr, orig, branch(OPS[how], addr, start[cave] + off))
    subst = {f"CAVE_{k}": f"0x{start[c] + o:X}" for k, (c, o) in CAVE_OFFSETS.items()}
    if INTERP120:
        subst["CAVE_EVENT3D"] = f"0x{start['EV120']:X}"
    for name, (addr, origs, src) in REWRITES.items():
        words = assemble(addr, src.format(**subst))
        assert len(words) == len(origs), f"rewrite {name}: {len(words)} words for {len(origs)}"
        for i, o in enumerate(origs):
            hooks[f"{name}+{4 * i:X}"] = (addr + 4 * i, o, words[addr + 4 * i])
    return caves, hooks, used


# WIDE, the map on the 4:3 screen: the emulator shows the middle 320 of the map picture's 400 px, so what the game
# puts at its sides is moved in. Shared code.bin drawing code, so one patch serves IE1 and IE2; it acts only while
# WORLD is fresh (the same stamp the emulator swaps the screens by). The numbers are relative to a 400 px picture
# centred at 0 (sprites) or starting at 0 (text).
# LABT: the text drawer's position store (s0 = x, s1 = y; r6 = the list, r8 = the manager). Every text of the map goes 40 px
# right. The goal line (y 220) is squeezed to 92 % too: the longest one of IE2 is ~337 px and only 320 are seen
# (all the goals of the two games' scripts were measured; the other lines lose half a pixel per letter).
# LABS: the sprite drawer's call (r1 = r6 = sprite: +0x10/14 size, +0x20/24 centre, +0x28 scale x). Place sign (3
# pieces 60x20 at y 109) and goal tag (88x40 at -103): 40 px right. The goal bar (y -107) is 288 px of an 8 px
# piece and a 24 px right end: the piece's scale 36 -> 26, the end 40 px left. Put back after the call.
# The map itself (sprites at depth -1 of the class whose vtable is in the CROs: the 256 x 192 map and its markers)
# is drawn 1.25 times bigger, so it fills the 4:3 screen under the sign and the goal bar, as on the DS: rows x and y
# of the current matrix times 1.25, y - 1.25 (the map's top edge, y 97, lands on 120), put back after the call. The blue backdrop (4 sprites 240 px high, drawn over
# the map with a hole for it) is left out.
# The pause menu's team panel (class in code.bin, obj + 8 bit 0x40 clear = top screen; sprites, the names in LABT, the
# pictures in LABP) keeps its shapes and loses width where it is plain: each player's cell is drawn as its columns
# 0-88 and 120-192 (192 -> 160 px), what is in it 14 px right (left cells) or 18 left (right ones), the pictures of
# the left cells 32 right; the box below as columns 0-101, 133-267 and 299-382 with its texts moved the same way.
MTX = 0x2DD12C                 # matrix stacks: +4 = the current matrix (row major)


def _fresh(tick, stamp):
    """flags LS while the overworld is on (clobbers tick and stamp)"""
    return f"""
        ldr {stamp}, =0x{WORLD:X}
        ldr {tick}, =0x{VBL_COUNT:X}
        ldr {stamp}, [{stamp}]
        ldr {tick}, [{tick}]
        sub {tick}, {tick}, {stamp}
        add {tick}, {tick}, #1              @ the stamp has bit 0 set: it can be one ahead
        cmp {tick}, #9"""


LABT_SRC = f"""{_fresh("r2", "r3")}
        bhi 9f
        sub r2, r6, r8                  @ this screen's list - the text manager: the bottom ones start at 0x77B24
        cmp r2, #0x77000
        bhs 9f
        vcvt.s32.f32 s2, s1
        vmov r2, s2                     @ y; r0 = x
        ldr r3, =0x42200000             @ 40.0: the map's
        cmp r2, #220
        beq 2f
        cmp r2, #5
        beq 8f
        cmp r2, #200                    @ the team's name: stays
        bhs 9f
        cmp r2, #168
        bhs 3f
        cmp r0, #200                    @ a player's name
        ldrlo r3, =0x41600000           @ 14.0
        ldrhs r3, =0xC1900000           @ -18.0
        b 8f
    3:  sub r2, r0, #128                @ the line of the level and the number of players
        cmp r2, #234 - 128
        bls 9f
        cmp r0, #128
        ldrlt r3, =0x42000000           @ 32.0
        blt 8f
        cmp r0, #312                    @ "Players" (its last letter starts before 312 in Spanish), then its number
        ldrlt r3, =0xC0800000           @ -4.0
        blt 8f
        ldr r3, =0x{MENUON:X}
        ldr r3, [r3]
        ldr r2, =0x{VBL_COUNT:X}         @ IE3 (see WORLD_3): the number starts at 335 and not at 322
        cmp r3, r2
        ldreq r3, =0xC1D00000           @ -26.0
        ldrne r3, =0xC1400000           @ -12.0
        b 8f
    2:  ldr r2, =0x3F6B851F             @ 0.92
        vmov s2, r2
        vmul.f32 s0, s0, s2
    8:  vmov s2, r3
        vadd.f32 s0, s0, s2
    9:  vstmia r1, {{s0, s1}}
        bx lr
        .ltorg"""
LABS_SRC = f"""
        push {{r3, r4, r5, lr}}
        ldr r4, [r6, #0x20]             @ x, scale x: put back at the end
        ldr r5, [r6, #0x28]{_fresh("r3", "ip")}
        bhi 5f
        ldr r3, [r7]
        cmp r3, #0x400000
        blo panel
        ldr r3, [r6, #0x70]
        cmp r3, #0
        bne 6f
        ldr r3, [r6, #0x24]
        ldr lr, [r6, #0x10]
        ldr ip, =0x42DA0000             @ 109.0
        cmp r3, ip
        ldreq ip, =0x42700000           @ 60.0: the sign
        cmpeq lr, ip
        beq 2f
        ldr ip, =0xC2CE0000             @ -103.0
        cmp r3, ip
        ldreq ip, =0x42B00000           @ 88.0: the goal tag
        cmpeq lr, ip
        beq 2f
        ldr ip, =0xC2D60000             @ -107.0
        cmp r3, ip
        bne 5f
        cmp lr, #0x41000000             @ 8.0: the goal bar
        ldreq ip, =0x41D00000           @ 26.0
        streq ip, [r6, #0x28]
        beq 5f
        ldr ip, =0x41C00000             @ 24.0: its end
        cmp lr, ip
        bne 5f
        ldr r3, =0xC2200000             @ -40.0
        b 3f
    2:  ldr r3, =0x42200000             @ 40.0
    3:  vmov s0, r4
        vmov s1, r3
        vadd.f32 s0, s0, s1
        vstr s0, [r6, #0x20]
    5:  blx r2
        str r4, [r6, #0x20]
        str r5, [r6, #0x28]
        pop {{r3, r4, r5, pc}}
    6:  ldr r3, [r6, #0x14]
        ldr ip, =0x43700000             @ 240.0: the backdrop, a frame over the map's sides: not drawn
        cmp r3, ip
        popeq {{r3, r4, r5, pc}}
        ldr r4, =0x{MTX + 4:X}
        ldr r4, [r4]
        vldmia r4, {{s8-s15}}
        vpush {{s8-s15}}
        ldr r3, =0x3FA00000             @ 1.25
        vmov s0, r3
        vmul.f32 s8, s8, s0
        vmul.f32 s9, s9, s0
        vmul.f32 s10, s10, s0
        vmul.f32 s11, s11, s0
        vmul.f32 s12, s12, s0
        vmul.f32 s13, s13, s0
        vmul.f32 s14, s14, s0
        vmul.f32 s15, s15, s0
        vsub.f32 s15, s15, s0
        vstmia r4, {{s8-s15}}
        blx r2
        vpop {{s8-s15}}
        vstmia r4, {{s8-s15}}
        pop {{r3, r4, r5, pc}}
    panel:
        ldr r3, [r7, #8]
        tst r3, #0x40                   @ of the bottom screen
        bne 5b
        ldr r3, =0x{MTX + 4:X}
        ldr r3, [r3]
        vldr s0, [r3, #0xC]
        vldr s1, [r6, #0x20]
        add r3, r7, #0x1000
        vldr s2, [r3, #0x28]
        vadd.f32 s0, s0, s1
        vadd.f32 s0, s0, s2
        vcvt.s32.f32 s0, s0
        vmov ip, s0                     @ about its centre on the screen (0 = the middle)
        ldr r3, [r6, #0x14]
        vmov s0, r3
        vcvt.s32.f32 s0, s0
        vmov r3, s0
        cmp r3, #80
        beq cell
        cmp r3, #64
        beq box
        bhi 5b                          @ the backdrop
        cmp ip, #40
        ldrlt r3, =0x41600000           @ 14.0
        ldrge r3, =0xC1900000           @ -18.0
        b 3b
    cell:
        push {{r0, r1, r2, r8, r9, r10}}
        cmp ip, #40
        movlt r10, #32
        movge r10, #0
        mov r8, #0
        mov r9, #88
        bl piece
        sub r10, r10, #32
        mov r8, #120
        mov r9, #192
        b last
    box:
        push {{r0, r1, r2, r8, r9, r10}}
        mov r10, #32
        mov r8, #0
        mov r9, #101
        bl piece
        mov r10, #0
        mov r8, #133
        ldr r9, =267
        bl piece
        mvn r10, #31
        ldr r8, =299
        ldr r9, =382
    last:
        bl piece
        pop {{r0, r1, r2, r8, r9, r10}}
        pop {{r3, r4, r5, pc}}
    piece:                              @ columns r8..r9 of the sprite, r10 px to the right
        ldr r0, [sp]
        ldr r1, [sp, #4]
        ldr r2, [sp, #8]
        push {{r3, lr}}
        vmov s0, r8
        vmov s1, r9
        vmov s2, r10
        vcvt.f32.s32 s0, s0
        vcvt.f32.s32 s1, s1
        vcvt.f32.s32 s2, s2
        ldr r3, =0x3F000000             @ 0.5
        vmov s3, r3
        vldr s4, [r6]
        vldr s5, [r6, #8]
        vldr s6, [r6, #0x10]
        vldr s7, [r6, #0x18]
        vldr s8, [r6, #0x20]
        vpush {{s4-s8}}
        vsub.f32 s8, s8, s7             @ left edge
        vadd.f32 s5, s4, s1
        vadd.f32 s4, s4, s0
        vsub.f32 s6, s1, s0
        vmul.f32 s7, s6, s3
        vadd.f32 s8, s8, s0
        vadd.f32 s8, s8, s7
        vadd.f32 s8, s8, s2
        vstr s4, [r6]
        vstr s5, [r6, #8]
        vstr s6, [r6, #0x10]
        vstr s7, [r6, #0x18]
        vstr s8, [r6, #0x20]
        blx r2
        vpop {{s4-s8}}
        vstr s4, [r6]
        vstr s5, [r6, #8]
        vstr s6, [r6, #0x10]
        vstr s7, [r6, #0x18]
        vstr s8, [r6, #0x20]
        pop {{r3, pc}}
        .ltorg"""
LABP_SRC = f"""
        push {{r4, r5}}{_fresh("r4", "r5")}
        bhi 1f
        ldr r4, =0x{MENUON:X}
        ldr r4, [r4]
        sub r4, r4, #1
        cmp r4, #0x800000               @ a code.bin address under the team panel, else 0 or the count of windows:
        bhs 1f                          @ the speaker's portrait of a dialog is a 64 px picture at the same x
        ldr ip, [sp, #8]                @ the picture's matrix, made on the caller's stack for this call
        ldr r4, [ip]
        ldr r5, =0x42800000             @ 64.0 wide
        cmp r4, r5
        bne 1f
        ldr r4, [ip, #0xC]
        ldr r5, =0x41880000             @ x 17 (IE2), 19 (IE1), 20 (IE3)
        sub r4, r4, r5
        cmp r4, #0x180000               @ 20 in IE3
        bhi 1f
        ldr r5, =0x42440000             @ + 32
        add r4, r5, r4, lsr #1
        str r4, [ip, #0xC]
    1:  pop {{r4, r5}}
        push {{r4, r5, r6, r7, r8, lr}} @ the moved instruction
        b 0x1A0734
        .ltorg"""
LABELS = {"LABT": (0x1A14BC, 0xEC810A02, "bl", LABT_SRC), "LABS": (0x21B7EC, 0xE12FFF32, "bl", LABS_SRC),
          "LABP": (0x1A0730, 0xE92D41F0, "b", LABP_SRC)}


def label_words(taken):
    """{addr: (orig, new)} of LABELS; their caves go in code.bin functions packed in place, none of them in taken."""
    from cdis import word
    import compact
    C0 = compact.load(0)
    blocks = [b for b in C0.free_blocks() if b[1] - b[0] >= 28 and not any(b[2] <= a < b[3] for a in taken)]
    out, used = {}, set()
    for name, (addr, orig, how, src) in LABELS.items():
        assert word(addr) == orig, f"{name}: {word(addr):08X}"
        got = split(src, [(b[0], b[1]) for b in blocks])
        assert got, f"no room for {name}"
        words, at, blks = got
        for b in [b for b in blocks if (b[0], b[1]) in blks]:
            used.add((b[2], b[3]))
            blocks.remove(b)
        out.update(words)
        out[addr] = branch(OPS[how], addr, at)
    p = {}
    for lo, hi in sorted(used):
        p.update(C0.compact(lo, hi)[0])
    p.update({a: (word(a), w) for a, w in out.items()})
    return p


def patches():
    """-> {addr: (orig, new)} for every word (code.bin caves have orig 0)."""
    caves, hooks, used = layout()
    from cdis import word
    import compact as C
    p = {}
    for lo, hi in sorted(used):                 # functions packed in place to make room for a cave
        p.update(C.compact(lo, hi)[0])
    for a, w in caves.items():
        p[a] = (word(a) if M1[0] <= a < M1[1] else 0, w)
    for a, o, n in hooks.values():
        p[a] = (o, n)
    p.update(WORDS)
    if HEX60:
        p.update(hex_words())
    if LIVE60:
        p.update(LIVE_WORDS)
    if MATCH60:
        p.update(MATCH_WORDS)
    if M30:                     # corners of the drawn lines: to a whole DS pixel (floor + 1) -> as they are (+ 1/2: same place on average)
        p[0xB5C790] = (0xE1A00620, 0xE2800B02)
        p[0xB5C794] = (0xE1A00600, 0xE12FFF1E)
    if FINE120:
        p[0xAD87FC] = (WORDS[0xAD87FC][0], hooks["WALK120"][2])
        p[0xAD8800] = (WORDS[0xAD8800][0], 0xE320F000)       # nop: the cave does the movgt
        p[0xB4D5C8] = (WORDS[0xB4D5C8][0], hooks["STUCK120"][2])
        p[0xB4D5CC] = (WORDS[0xB4D5CC][0], 0xE320F000)       # nop: the cave does the compare
        p[0xAD8A28] = (0xC1A07005, 0xE320F000)                # nop: MOVE2 does the movgt
    if WIDE:
        p.update(label_words(p))
        p.update(WORLD_CULL1)
    if WIDEM:
        p.update(TOUCH_WORDS)
        p.update(TOUCH_WORDS1)
    return p


def apply(emu, check=True):
    """Write the patch into a bench emulator right after load_state (before the JIT compiles it)."""
    p = patches()
    if check:
        bad = [f"{a:08X}" for a, (o, _) in p.items() if emu.read(a) != o]
        assert not bad, "unexpected original words at " + " ".join(bad)
    for a, (_, n) in p.items():
        emu.write(a, n, 4)
    emu.write(FLAG, 0, 4)


if __name__ == "__main__":
    for a, (o, n) in sorted(patches().items()):
        print(f"{a:08X} {o:08X} -> {n:08X}")
