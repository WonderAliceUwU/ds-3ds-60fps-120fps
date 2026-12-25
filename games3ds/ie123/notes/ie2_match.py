"""IE2 matches at real 60 Hz logic: port of patch60's IE1 LIVE60 / DUEL / THINK / banner work to ina_main2.cro.

Same design as IE1 (see patch60.py and GAME.md "sixth/seventh session"): the IE2 match logic 0xAA6200 runs
every VBlank in live play (state 4) and in duels (state 11); FLAG (code.bin gate) is set by those branches,
LPAR flips on each 60 Hz update, DEC is 1 on exactly one update per 2 VBlanks, and per-update timers, rolls
and steps use DEC or are halved. FLAG/LPAR/DEC live in code.bin bss and are shared with IE1 (one game runs at
a time); IE2 keeps its own SCALE copy (SCALE2).

Caves go into blocks freed inside ina_main2 by compact.py (CRO 2 instance), hooked only from ina_main2
(it is mapped only while IE2 runs, at 0x9EC000, overlapping IE1's range: never apply both to one state).

    from ie2_match import apply; apply(emu)    # bench, IE2 state, right after load_state (field words too)
    ie2_match.py                                # list words
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch60 as P  # noqa: E402
from hook import assemble, branch, split  # noqa: E402

M2 = (0x009EC000, 0x00C8B000)
MGR = 0x0857FAF8                # IE2 match manager
FLAG, LPAR, DEC = P.FLAG, P.LPAR, P.DEC
SCALE2 = P.FLAG + 0x18          # IE2: original move step (mgr+0x11904) and ball dt (mgr+0x11908), 0 until seen
PANEL = P.FLAG + 0x50           # IE2: 1 during the duel panel's text calls (NAMEK, CONDK); +4 = CONDK's saved lr
ON = os.environ.get("IE_IE2MATCH", "1") == "1"

# name: (hook address, original word, how, cave source)
HOOKS = {
    # live play: end of the live branch of 0xAA6200 (nop at 0xAA6750, then nop, `b 0xAA6784` = `mov r0, r4`).
    # duel: state 11 -> 0xAA6358 `mov r0, r4` (then `bl 0xB21A94`, the whole duel). Both: FLAG = 2, LPAR flips.
    "LIVE": (0xAA6750, 0xE320F000, "bl", f"""
        ldr ip, =0x{FLAG:X}
        ldr r0, [ip, #4]
        eor r0, r0, #1
        str r0, [ip, #4]
        mov r0, #2
        str r0, [ip]
        mov r0, r4
        bx lr
        .ltorg"""),
    # 0xAA6200, first call of every match update (`bl 0xB20774`, r0 = proc): DEC for this update, and the
    # move step / ball dt for it (halved on 60 Hz updates, originals kept in SCALE2), like IE1's DEC.
    "DEC": (0xAA621C, 0xEB01E954, "bl", f"""
        push {{r0, r1, r2, r3}}
        ldr ip, =0x{FLAG:X}
        ldr r0, [ip]
        cmp r0, #0
        ldrne r1, [ip, #4]
        moveq r1, #1
        str r1, [ip, #8]
        ldr r3, =0x{MGR + 0x11904:X}
        add ip, ip, #0x18
        ldr r1, [ip]
        cmp r1, #0
        ldreq r1, [r3]
        streq r1, [ip]
        cmp r0, #0
        asrne r1, r1, #1
        str r1, [r3]
        ldr r1, [ip, #4]
        cmp r1, #0
        ldreq r1, [r3, #4]
        streq r1, [ip, #4]
        cmp r0, #0
        asrne r1, r1, #1
        str r1, [r3, #4]
        ldr r3, =0x{MGR:X}
        ldr r3, [r3, #0xB7C]
        cmp r3, #0
        strne r1, [r3, #8]
        pop {{r0, r1, r2, r3}}
        b 0xB20774
        .ltorg"""),
    # 0xAA6200 live play: clock tick 0xB05D78(mgr, 0) on DEC updates only
    "TICK": (0xAA627C, 0xEB017EBD, "bl", f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        bxeq lr
        b 0xB05D78
        .ltorg"""),
    # match process 0xB25F64, live play: tail call 0xB05F10(mgr, 1) = per-player countdowns (IE1 0xA9B890)
    "TAIL": (0xB25FFC, 0xEAFF7FC3, "b", f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        bne 0xB05F10
        bx lr
        .ltorg"""),
}
ENTRIES = {
    "DUEL": (0xAA6358, 0xE1A00004, "bl", "LIVE", 0),
}
# per-update calls run on DEC updates only (return 0 otherwise): name: (call site, original word, function)
DEC_CALLS = {
    # match process: 2D banner/text layer manager 0xAE4ED0(0x8571DF0, 0) (IE1 R_B4DD38)
    "R_BANNER": (0xB25FA4, 0xEBFEFBC9, 0xAE4ED0),
}
# per-update timers: name: (address, original word, condition, instruction using ip = DEC)
DEC_SITES = {
    "T_P100": (0x9F71CC, 0xC2430001, "gt", "sub r0, r3, ip"),   # [[player+0xEC]+0x20] timer (IE1 player+0x100), in 0x9F6F10
    "T_P108": (0x9F8B84, 0xE2411001, "", "sub r1, r1, ip"),     # [[player+0xEC]+0x28] give-up countdown, steering 0x9F85E0
    "T_STAM": (0xB02510, 0xE2800001, "", "add r0, r0, ip"),     # stamina recovery counter, 0xB024D0
    "T_P115": (0xA0782C, 0xE2811001, "", "add r1, r1, ip"),     # state-9 phase [[player+0xEC]+0x2D], 0xA076F8
    "T_M572": (0xAC795C, 0xE2411001, "", "sub r1, r1, ip"),     # manager update 0xAC77F8: mgr+0x1187C timeout
    "T_DRIB": (0x9FAB18, 0xE2800001, "", "add r0, r0, ip"),     # dribble phase
    # 0xB217DC, called for the states that share the live branch (0x23/0x29/0x2B/0x3C run at 60 too): their
    # end countdown [proc+0x10] (goal celebration 0x2B, player report 2026-12-13: "celebration too fast")
    "T_PR10A": (0xB21818, 0xE2400001, "", "sub r0, r0, ip"),    # state 0x23
    "T_PR10B": (0xB219F0, 0xE2400001, "", "sub r0, r0, ip"),    # states 0x29/0x2B (celebration)
}
# manager update 0xAC77F8, AI think section 0xAC7C8C-0xAC7D30 (IE1 THINK): only on DEC updates; mgr+0xB94 then
# counts DEC updates (threshold 10 at 0xAC7D08 unchanged)
HOOKS["THINK"] = (0xAC7C8C, 0xE2847C0B, "bl", f"""
        add r7, r4, #0xB00
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        bxne lr
        b 0xAC7D30
        .ltorg""")
# static words (IE1 LIVE_STEP2)
WORDS = {
    0xA09190: (0x266, 0x133),            # literal: accel per update 0.15 -> 0.075
    0x9F90A8: (0x266, 0x133),            # literal: steering accel floor, same
    0xA0F6D8: (0xE3A0107B, 0xE3A0103D),  # braking M*0x7B -> M*0x3D per update
    0x9F8E00: (0xE0818081, 0xE04881C8),  # sharp turn: speed*0.75 -> speed*0.875 per update
    0x9F8E0C: (0xC2811B01, 0xC2811C02),  # sharp turn heading +0x71C -> +0x390 per update
    0x9F8E10: (0xC2811FC7, 0xC2811E19),
    0x9F8E14: (0xD2811B3E, 0xD2811B3F),  # and -0x71C -> -0x390
    0x9F8E18: (0xD28110E4, 0xD2811070),
    0xBF49D0: (0xE2400B02, 0xE2400B01),  # rolling ball: speed -= 0x800 -> 0x400 per update
    0xBF4A94: (0xE08002C2, 0xE0800342),  # ball spin += speed>>5 -> >>6
    0xA07190: (0xE351001E, 0xE351003D),  # AI cycle of 31 updates -> 62
}
if P.M30:   # original match logic (patch60 M30): only the marks of live play and duels and what the match process also
    HOOKS["MSTATE"] = (0xAA6280, 0xE5D4000C, "bl", f"""
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        ldrb r0, [r4, #0xC]
        bx lr
        .ltorg""")                                                  # every state of the match process, as in IE1
    # calls on draw-only passes stay: the banner layer and TAIL (the per-player countdowns; IE1 only calls them after an
    # update, here they ran 4 times too fast). DEC is 1 on updates and 0 on those passes.
    for _n in ("DEC", "TICK", "THINK"):
        del HOOKS[_n]
    DEC_SITES.clear()
    WORDS.clear()
if P.INTERP120:
    WORDS[0xA32914] = (0x9A00000B, 0x9A000012)      # hops in a scene end at once with 0 steps, as 0xAC9A7C in patch60
    WORDS[0xB376CC] = (0xE3500000, 0xE3700001)      # encounter dice: the timer (even) fires at -2; steps of 1 fired it at -1, every 61 instead of 62
if P.MENU60:
    WORDS.update({    # auto-repeat in the main loop 0xBF3034 made real-time (see patch60 MENU60 WORDS)
        0xBF3028: (0xE3A0900E, 0xE5156008),  # mov sb, #0xe   -> ldr r6, [r5, #-8] (delta 0x8566468)
        0xBF302C: (0xE0607800, 0xE6E26016),  # rsb r7, r0, r0, lsl #16 -> usat r6, #2, r6 (cap 3)
        0xBF3030: (0xE1A06000, 0xE286901A),  # mov r6, r0 (1) -> add sb, r6, #26
        0xBF3084: (0xE0070080, 0xE1A00080),  # and r0, r7, r0, lsl #1 -> lsl r0, r0, #1
        0xBF304C: (0xE35B0010, 0xE35B0021),  # cmp fp, #0x10  -> #0x21
        0xBF305C: (0x928BB001, 0x908BB006),  # addls fp, fp, #1 -> addls fp, fp, r6
    })
# iz2_ main screens with the gate open (see patch60 ADV_VT1): field map + menu screens. Not listed: Wc*, Tournament,
# MovieView, story 3D scenes, mini-games.
ADV_VT2 = [
    0xC17188,                                   # CMainAdventureScreenMap
    0xC15C9C, 0xC15DA8, 0xC16230, 0xC162A8,     # MenuScreen Item, Shop, Equip, Minna
    0xC1675C, 0xC167D4, 0xC1684C, 0xC168C4,     # Binder, Emblem, Option, Tokkun
    0xC16D78, 0xC17200, 0xC17754, 0xC177E0,     # Uniform, Waza_den, EnterName, Formation
    0xC17858, 0xC18250, 0xC182C8, 0xC18340,     # GlobalMap, CharaSelect, EmblemCheck, HenseiStory
    0xC183B8, 0xC18430, 0xC18CA4, 0xC18D94,     # ReplaceUnit, SelectField, HenseiTsushin, SpecialCommand
    0xC19464,                                   # TokkunCharaSelect
    0xC15D14, 0xC16AF0, 0xC17018, 0xC18A1C, 0xC18F20, 0xC18FC8, 0xC1905C,   # Save (+ vtables sharing its GetName)
]
# IE2 adventure phase (field, pause menu and the menu screens behind it) at 60 (session 10, port of patch60
# HOOKS["ADV"]): adventure screen-manager dispatcher 0xB3624C (same bytes as IE1's 0xB926BC; the other copy,
# 0xA2F0B0, is the base class used by the other phase managers), called from the main loop at 0xBF3314.
if P.MENU60 and P.WIDE:
    HOOKS["WORLD"] = (None, None, None, P.world_text(0xC17188, 0xC15EBC, 0xC185E0, P.MENUS2, 0xB36250))
if P.MENU60:
    HOOKS["ADV"] = (0xB3624C, 0xE3510000, "b", f"""
        ldr r2, [r0, #0x2C]             @ main screen
        cmp r2, #0
        beq done
        ldr r2, [r2]
        adr ip, table
    next:
        ldr r3, [ip], #4
        cmp r3, #0
        beq done
        cmp r3, r2
        bne next
        ldr ip, =0x{FLAG:X}
        mov r2, #2
        str r2, [ip]{P.ADVFINE}
    done:
        cmp r1, #0
        b {"@@WORLD@@" if P.WIDE else "0xB36250"}
    table:
        .word {", ".join(f"0x{v:X}" for v in ADV_VT2)}, 0
        .ltorg""")

# IE2 title screen (session 11, see patch60 HOOKS["TITLE"]): generic dispatcher 0xA2F0B0 (r1 = 0 main screen, then
# 1 sub screen, once each per update), main screen iz2_CMainTitleScreenInit (vtable 0xC164AC), same object layout as
# IE1 (state byte +0xC, idle countdown +0x28 in state 4, fade-out state 5 left at 30). Unlike IE1, the IE2 title's
# logo/sparkle sequence is timed by the SUB screen (0x15653190 in ie2_title.st: frame counter +0x1C with keyframe
# events, sub-state +0x20, more per-update timers): it runs on one update per 2 VBlanks (HPAR, flipped by the
# main-screen call at 60, 1 at 30) and the dispatcher returns 0 on the others, as it does after an update.
FADE60 = os.environ.get("IE_FADE60", "1") == "1"   # screen fader real-time at 60 (session 12)
VM30 = os.environ.get("IE_VM30", "1") == "1"       # event script VM at 30 Hz with a doubled delta (session 12)
CAM3D = os.environ.get("IE_CAM3D", "1") == "1"     # EVENT3D gate keyed on the camera anim (session 12)
VT_TITLE2 = 0xC164AC
VT_LOGO2 = 0xC161B8             # iz2_CMainLogoScreenDCBmp: its manager keeps updating under the title, skipped likewise
if P.TEXTW:   # proportional Latin text (see patch60 TEXTW): same function, `movgt sl, sb` at 0xA1FA30
    HOOKS["TEXTW"] = (0xA1FA30, 0xC1A0A009, "b", P.textw_src(0xA1FA30, 0xA1FB1C))
    HOOKS["NAMEK"] = (0xB6781C, 0xE12FFF3C, "bl", P.namek_src(0xC01EB0, PANEL))   # duel team names, IE2 sites
    ENTRIES["NAMEK2"] = (0xB678C8, 0xE12FFF3C, "bl", "NAMEK", 0)
    # Translation v3.2 (2026-12-15): its text mode ([base+0xEEF78] = 1, set by its own caller patches) skips the
    # fixed pitch (sb = 0), takes the raw glyph width as the advance and draws each glyph at the absolute x/y
    # (`moveq r3, r6` / `streq r8, [sp, #4]` at 0xA1FC80), unscaled. But this function gives every glyph its own
    # sprite slot ([sp+0x38], a grid of W/8 columns) and the duel panel draws each slot at its grid origin, 8 units
    # = 10 px apart: the original subtracts the slot origin (x - 8 * column, scaled 1.25). So in the panel every
    # letter got +10 px ("M e t e   e l"), and a name longer than one slot row (14 glyphs) went on in the next slot
    # row, one line down ("Los Plant / cha"). PANEL (set by NAMEK and CONDK around the panel's three text calls,
    # 0xB67768 condition, 0xB6781C/0xB678C8 names) makes
    # CELL subtract the slot origin in px (x - 10 * column, y - 10 * row; the condition, PANEL = 2, 6 px in from the
    # box border) and GAP narrow the small font (names) by 1 px (its widths carry 2 px of bearing: 3 px gaps against
    # the condition's 1-2). Other mode-1 text untouched.
    HOOKS["CONDK"] = (0xB67768, 0xEBFE945E, "bl", f"""
        ldr r1, =0x{PANEL:X}
        str lr, [r1, #4]                @ not on the stack: the callee reads its stack arguments
        mov lr, #2                      @ 2 = condition (CELL: left margin)
        str lr, [r1]
        mov r1, #0x384                  @ the site's r1
        bl 0xB0C8E8                     @ text box routine -> layout call at 0xB0C9B0
        ldr r1, =0x{PANEL:X}
        mov r2, #0
        str r2, [r1]
        ldr pc, [r1, #4]
        .ltorg""")   # duel panel condition text ("Condicion para ganar"), same panel function as NAMEK
    HOOKS["CELL"] = (0xA1FC7C, 0xE3510001, "b", f"""
        cmp r1, #1                      @ v3.2 text mode
        bne 0xA1FC8C
        ldr r1, =0x{PANEL:X}
        ldr r1, [r1]
        cmp r1, #0
        moveq r3, r6                    @ not the panel: as v3.2
        streq r8, [sp, #4]
        beq 0xA1FCB4
        sub r1, r6, ip                  @ 8 * slot column (ip = x - 8 * column)
        sub r3, ip, r1, asr #2          @ x - 10 * column
        ldr r2, [sp, #0x38]             @ slot index
        sub r2, r2, r1, lsr #3          @ row * columns
        ldr r1, [sp, #0x44]             @ columns
        mov ip, r8
        cmp r1, #0
        ble 2f
    1:  cmp r2, r1
        subge r2, r2, r1
        subge ip, ip, #10               @ y - 10 * row
        bge 1b
    2:  str ip, [sp, #4]
        ldr r1, =0x{PANEL:X}
        ldr r1, [r1]
        cmp r1, #2
        addeq r3, r3, #6                @ condition: 6 px margin (v3.2's leading narrow glyph sat on the border)
        b 0xA1FCB4
        .ltorg""")
    HOOKS["GAP"] = (0xA1FA48, 0xE35A0001, "b", f"""
        cmp sl, #1                      @ v3.2 text mode: advance = glyph width
        bne 0xA1FA54
        mov sl, r0
        ldr r1, =0x{PANEL:X}
        ldr r1, [r1]
        cmp r1, #0
        ldrne r1, [r5, #0x24]           @ font
        cmpne r1, #0
        subne sl, sl, #1                @ panel, small font: 1 px narrower
        b 0xBFD6B8                      @ v3.2's own next step
        .ltorg""")
    # Status screen with v3.2 (2026-12-16, player report "Mar k", "K evin", "Ja ck"; GAME.md "Player report
    # 2026-12-15 22:00"). FLOOR: the slot-relative draw position (x - 8 * column, y - 8 * row, times 1.25) is
    # converted toward zero. v3.2 text runs past its slots (negative values), so it rounds up there and down
    # elsewhere: letters 1 px uneven, and the glyphs past the 14th of a row (slot row 1, y - 8 < 0) land 1 px lower
    # ("Arietes Maníacos"). Round toward minus infinity instead (FPSCR RMode for one vcvtr, restored); equal for
    # values >= 0, so the original layout is unchanged.
    HOOKS["FLOOR"] = (0xA1FC50, 0xEEBD0AC0, "bl", P.FLOOR_SRC)
    ENTRIES["FLOOR2"] = (0xA1FC68, 0xEEBD0AC0, "bl", "FLOOR", 0)
    # LIGW (tried, off): v3.2 sends codes >= 0x88 (its letters and two-letter pieces in kanji code points) to a fixed cell
    # (small font: 8 units = 10 px) unless its -1 mode recentres them. On the status screen's names (small font,
    # other markers) a one-letter glyph after a piece sat 2-4 px too far. Outside mode 1 and the -1 marker,
    # small-font codes >= 0x88 take the width path like Latin letters (needs v3.2's FONT8 widths fixed: charW =
    # glyphW, done in fixfonts.py, ../ie123-traduccion-fixes/).
    # Not hooked: with it (and v3.2's FONT8 widths/bearings made Latin-like) "Kevin" and "Tod" were right but "Jack"
    # became "Ja dk" (bench 2026-12-16). Kept for the next try:
    # HOOKS["LIGW"] = (0xA1FB14, 0xE51F3250, "b", P.ligw_src(0xA1FA44, 0xBFD658))
if P.TITLE60:
    HOOKS["TITLE"] = (0xA2F0B0, 0xE3510000, "b", f"""
        ldr r2, [r0, #0x2C]
        cmp r2, #0
        beq done
        ldr r3, [r2]
        ldr ip, =0x{VT_LOGO2:X}
        cmp r3, ip
        beq logo
        ldr ip, =0x{VT_TITLE2:X}
        cmp r3, ip
        bne done
        ldrb r3, [r2, #0xC]             @ title state
        cmp r3, #5                      @ fade-out to the next screen: stays at 30
        beq done
        ldr ip, =0x{FLAG:X}
        cmp r1, #0
        bne sub
        ldr r1, [ip]
        cmp r1, #1                      @ the last frame went through the gate at 60
        ldr r1, [ip, #0x20]
        eoreq r1, r1, #1
        movne r1, #1
        str r1, [ip, #0x20]             @ HPAR: 1 = the sub screen runs on this update
        cmp r3, #4                      @ idle countdown to the demo, -1 per update: undone on the other updates
        bne open
        cmp r1, #0
        ldreq r3, [r2, #0x28]
        addeq r3, r3, #1
        streq r3, [r2, #0x28]
    open:
        mov r3, #2
        str r3, [ip]
        mov r1, #0                      @ main-screen call
    done:
        cmp r1, #0                      @ moved instruction
        b 0xA2F0B4
    logo:                               @ the logo manager (top-screen bitmap sequence) under the title
        ldr ip, =0x{FLAG:X}
        ldr r3, [ip]
        cmp r3, #0                      @ gate closed (boot logos, anything at 30): as the original
        beq done
    sub:
        ldr r3, [ip, #0x20]
        cmp r3, #0
        bne done
        mov r0, #0                      @ skipped on this update (the dispatcher returns 0 after an update too)
        bx lr
        .ltorg""")
    # Screen fader step 0xAEA7E0 (per-screen fade at 0x085A27E8 + 8 * screen, one step per update), called from the
    # base phase manager's method 0xA2F060 (main loop 0xBF3694, after the dispatcher): the title's sub screen waits
    # on it, so it is skipped on the same updates as the sub screen while the title or logo screen has the gate open.
    # FADE60 (session 12, `IE_FADE60=0` = off): everywhere else the fader runs once per 2 VBlanks whenever the engine
    # delta is 1 (any scene at 60 Hz updates): skipped on odd VBlank counts (0x2B3AFC). Field events wait on these
    # fades (bus exit, fade-ins after a load): at 60 they were 2x and the scripts ran ahead of the original.
    HOOKS["TFADE"] = (0xA2F070, 0xEB02EDDA, "bl", f"""
        ldr r1, [r4, #0x2C]
        cmp r1, #0
        beq gen
        ldr r1, [r1]
        ldr ip, =0x{VT_TITLE2:X}
        cmp r1, ip
        ldrne ip, =0x{VT_LOGO2:X}
        cmpne r1, ip
        bne gen
        ldr ip, =0x{FLAG:X}             @ title / logo: skipped with the sub screen (HPAR 0)
        ldr r1, [ip]
        cmp r1, #2
        bne go
        ldr r1, [ip, #0x20]
        cmp r1, #0
        bxeq lr
        b go
    gen:
        {"" if FADE60 else "b go"}
        ldr ip, =0x08566468             @ IE2 engine delta
        ldr r1, [ip]
        cmp r1, #1
        bne go
        ldr ip, =0x002B3AFC             @ VBlank count
        ldr r1, [ip]
        tst r1, #1
        bxne lr
    go:
        b 0xAEA7E0
        .ltorg""")

if FADE60:
    # The adventure phase manager (field, menus, story scenes) has its own copy of that method, 0xB36028: same rule.
    HOOKS["AFADE"] = (0xB36038, 0xEBFED1E8, "bl", f"""
        ldr ip, =0x002B3AFC             @ stamp ADVVB (VM30 runs at 30 only in the adventure phase)
        ldr r1, [ip]
        ldr ip, =0x{FLAG + 0x30:X}
        str r1, [ip]
        ldr ip, =0x08566468             @ IE2 engine delta
        ldr r1, [ip]
        cmp r1, #1
        bne go
        ldr ip, =0x002B3AFC             @ VBlank count
        ldr r1, [ip]
        tst r1, #1
        bxne lr
    go:
        b 0xAEA7E0
        .ltorg""")

# VM30 (session 12, `IE_VM30=0` = off): the field/story event script VM. Its per-update function copies the engine
# delta to [ctx+0x178] (0xA4FF18-0xA4FF24; every wait command subtracts it) and walks the command list
# (0xAE28E8). Waits were real time, but every command that yields costs one update, so at 60 a scene's script ran
# ahead (car park ie2_s03c: first box 22 VBlanks early, its text 27). Hook on `ldr r0, =0x08566468`: while the
# delta is 1, an update less than 2 VBlanks after the last one that ran the VM skips it (lr -> the function's exit
# 0xA50018, as when nothing runs; several script contexts in one update share the decision) and the others run it
# with delta 2 (session 13: it was "odd VBlanks skip", but a match calls the VM from its special-move scene on odd
# VBlanks only, so the move stalled until the camera's tail dropped to 30: Retroid freeze between animations) (VMD holds the value the original `ldr r0, [r0]` then reads), so the VM steps exactly
# as at 30 while the field around it renders at 60.
VMD = P.FLAG + 0x2C
ADVVB = P.FLAG + 0x30           # VBlank count of the last adventure-phase update (stamped by AFADE)
if VM30:
    HOOKS["VM30"] = (0xA4FF18, 0xE59F0110, "bl", f"""
        ldr r0, =0x08566468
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
        bne 0xA50018                     @ the function's exit (cave and VM are in the same CRO)
        mov r0, #2
    store:
        ldr ip, ={VMD:#x}
        str r0, [ip]
        mov r0, ip
        bx lr
        .ltorg""")

for _n, (_a, _o, _f) in DEC_CALLS.items():
    HOOKS[_n] = (_a, _o, "bl", f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        cmp ip, #0
        moveq r0, #0
        bxeq lr
        b 0x{_f:X}
        .ltorg""")
if P.STEPS120:
    HOOKS["R_BANNER"] = P.whole_step(HOOKS["R_BANNER"])


# IE2 special-move 3D cutscenes: update method 0xB2F82C of iz2_CMainPlayScreenEvent3D (vtable 0xC16E8C +0x1C),
# same shape as IE1's 0xB8E0A4 (see patch60 REWRITES["EVENT3D"]): its tail 0xB2F8E0-0xB2F930 is rewritten in
# place, the gate opens only while anim entry 0 plays (speed != 0), and the clock tick 0xB05D78 runs every other
# update. r5 = 0x08566188 (event anim manager), literals: 0x0857FAF8 at 0xB2F958, 0x08573324 at 0xB2F940.
# CAM3D (session 12, `IE_CAM3D=0` = old rule): the gate keys on the cutscene camera anim instead, the anim player
# in [0x08566268] (r4 still holds that address here, set at 0xB2F8D0): +0x1E4 = its speed, nonzero while a
# camera anim plays, and +0x1EC = "segment ended" flag (set when a camera segment ends; the duel sets it at the
# end of the move, VBlank 321-333, which must stay at 30 or the cutscene ends 19 VBlanks early). [0x08566268] is
# a manager created at boot, never 0. Gate open = speed != 0 and +0x1EC == 0. That covers the special moves (VBlank 255-333 of ie2_duel.st, entry 0 plays 248-320) and
# the pre-match stadium flyover, which binds no anim entry at all (ie2_pre.st, from VBlank 49). The camera
# player steps by the delta, so the flyover keeps its original length at 60.
_EV3D_ENTRY = """ldr r1, [r5]
        ldr r1, [r1, #0xC]
        cmp r1, #0
        ldrne r1, [r1, #0x10]
        cmpne r1, #0
        ldrne r1, [r1, #0x948]"""
_EV3D_CAM = """ldr r1, [r4]
        ldr r2, [r1, #0x1EC]
        cmp r2, #0
        ldreq r1, [r1, #0x1E4]
        movne r1, #0
        nop"""
if P.INTERP120:                 # the word's upper half is ANIM's mark (patch60): only the flag's byte
    _EV3D_CAM = _EV3D_CAM.replace("ldr r2, [r1, #0x1EC]", "ldrb r2, [r1, #0x1EC]")
# 120 Hz "fine" mode for the IE2 field (patch60 FINE120: the IE1 design and words, here for ina_main2). D2/HALF/MASK
# are the same bss words as IE1 (one game runs at a time); the IE2 caves compute them from ina_main2's main loop.
_D2, _HALF, _MASK = P.D2, P.D2 + 0xC, P.D2 + 0x10


def _d2_2():
    """nngxGetVSyncCount thunk of ina_main2 (0x9ED648); the main loop's call returns to 0xBF3D80 (r8 = its last
    count): virtual count, as patch60's D2/D2B/D2C. INTERP120: patch60's D2T source, in two caves."""
    if P.INTERP120:
        if P.M30:
            HOOKS["FADEW_2"] = (None, None, None, P.FADEW)
        HOOKS["D2E_2"] = (None, None, None, P.D2T_C.replace("@@FADEW@@", "@@FADEW_2@@"))
        if P.M30:
            for _k in ("D2N", "D2M"):
                HOOKS[_k + "_2"] = (None, None, None, P.HOOKS[_k][3].replace("@@D2E@@", "@@D2E_2@@").replace("@@D2N@@", "@@D2N_2@@"))
        HOOKS["D2C_2"] = (None, None, None, P.D2T_B.replace("@@D2E@@", "@@D2E_2@@").replace("@@D2M@@", "@@D2M_2@@"))
        HOOKS["D2B_2"] = (None, None, None, "\n        bl @@RESTI_2@@" + P.D2T_A + "\n        b @@D2C_2@@\n        .ltorg")
        return (0x9ED648, 0xE51FF004, "b", """
        push {r4, lr}
        bl 0x1BFC84
        ldr r1, =0xBF3D80
        ldr r2, [sp, #4]
        cmp r2, r1
        popne {r4, pc}
        b @@D2B_2@@
        .ltorg""")
    return (0x9ED648, 0xE51FF004, "b", f"""
        push {{r4, lr}}
        bl 0x1BFC84
        ldr r1, =0xBF3D80
        ldr r2, [sp, #4]
        cmp r2, r1
        popne {{r4, pc}}
        mov r4, r0
        svc #0x28
        ldr ip, =0x{_D2:X}
        ldr r2, [ip, #8]
        str r0, [ip, #8]
        sub r0, r0, r2
        ldr r3, [ip, #0x14]
        add r2, r4, r3
        sub r1, r2, r8
        cmp r1, #1
        cmpeq r0, #0x340000
        ldrlo r2, [ip, #4]
        addlo r1, r1, r2
        andlo r2, r1, #1
        strlo r2, [ip, #4]
        asrlo r1, r1, #1
        str r1, [ip]
        sbc r2, r2, r2
        str r2, [ip, #0xC]
        and r2, r2, #2
        orr r2, r2, #1
        str r2, [ip, #0x10]
        add r0, r8, r1
        sub r3, r0, r4
        str r3, [ip, #0x14]
        pop {{r4, pc}}
        .ltorg""")


if P.FINE120:
    HOOKS["D2_2"] = _d2_2()
    HOOKS["FIELD120_2"] = (0xA4366C, 0xC3A00002, "bl", f"""
        ldr ip, =0x{_HALF:X}
        ldr r0, [ip]
        cmp r1, #0
        movgt r0, #1
        cmp r0, #0
        bxeq lr
        ldr ip, =0x{FLAG:X}
        mov r0, #2
        str r0, [ip]
        mov r0, #4
        str r0, [ip, #0x{P.FINE - FLAG:X}]
        str r0, [ip, #0x{P.FINE + 8 - FLAG:X}]
        mov r0, #1
        cmp r0, #0
        bx lr
        .ltorg""")
    for _n, _a in (("WALK120_2A", 0xA432B4), ("WALK120_2B", 0xA42A50)):
        HOOKS[_n] = (_a, 0xE1560000, "bl", f"""
        ldr ip, =0x{_HALF:X}
        ldr ip, [ip]
        asr r0, r0, #1
        cmp ip, #0
        asrne r6, r6, #1
        asrne r0, r0, #1
        cmp r6, r0
        movgt r6, r0
        bx lr
        .ltorg""")
        WORDS[_a + 4] = (0xC1A06000, 0xE320F000)
    HOOKS["STUCK120_2"] = (0xAE34D8, 0xE35B0000, "bl", f"""
        ldr ip, =0x{_HALF:X}
        ldr ip, [ip]
        lsl r0, r0, #1
        cmp ip, #0
        lslne r0, r0, #1
        cmp fp, #0
        bx lr
        .ltorg""")
    WORDS[0xAE34DC] = (0xE320F000, 0xE320F000)
    # per-actor countdown [obj+0x2E] -= steps (patch60 CDOWN): D2 while HALF
    HOOKS["CDOWN_2"] = (0xA43908, 0xE5992000, "bl", f"""
        ldr r2, [sb]
        ldr ip, =0x{_D2:X}
        ldr r1, [ip, #0xC]              @ HALF (r1 is loaded next by the caller)
        cmp r1, #0
        ldrne r2, [ip]                  @ D2
        bx lr
        .ltorg""")
    for _name, _load in (("AFADE", f"        ldr ip, =0x{_MASK:X}\n        ldr ip, [ip]\n        tst r1, ip\n"),
                         ("VM30", f"        ldr r2, [ip, #0x{_MASK - ADVVB:X}]\n        tst r1, r2\n")):
        if _name in HOOKS:
            _a, _o, _how, _src = HOOKS[_name]
            assert _src.count("        tst r1, #1\n") == 1
            _src = _src.replace("        tst r1, #1\n", _load)
            _cmp = {"AFADE": ("        cmp r1, #1\n        bne go\n", "        cmp r1, #1\n        bhi go\n"),
                    "VM30": ("        cmp r0, #1\n        bne store\n", "        cmp r0, #1\n        bhi store\n")}[_name]
            assert _src.count(_cmp[0]) == 1      # delta 0 or 1 -> the count rule (patch60 FINE120)
            HOOKS[_name] = (_a, _o, _how, _src.replace(*_cmp))


# 120 Hz "interpolated" mode for the IE2 field (patch60 INTERP: 60 Hz logic, every other VBlank a draw-only pass
# with delta 0, camera and billboard nodes at the midpoint of the last two updates on the L pass). Same caves as
# IE1 (patch60.HOOKS sources, names + "_2"), with ina_main2's sites (2026-12-19, by code shape + RAM check on
# field_m2boot.st):  IE1 -> IE2
#   main-loop input skip `cmp r4, #0`        0xC17E68 -> 0xBF2FBC
#   camera build after the screen dispatch   0xC18250 `bl 0xB5B5C8` -> 0xBF33F4 `bl 0xAF20FC` (same function)
#   camera manager                           [0x86098A0] -> [0x8566168] (entry +[+0x5F0]*0x130, eye +0x68, target +0x74)
#   billboard/sprite node manager            [0x86099E0] -> [0x85662A8] (list +0x28, next +0x20, position +0xC;
#                                            node setter 0xABB770 -> 0xA2303C, identical code)
#   field update steps `movgt r0, #2`        0xAD90FC -> 0xA4366C (FIELDI: FLAG, both FINE countdowns, marker)
#   fader step / VM exit (AF0, VM0)          0xB53B74 -> 0xAEA7E0, 0xB4B368 -> 0xA50018 (returns 1 itself)
# The INT words (0x42FC00) and D2/HALF/MASK are the same bss words as IE1 (one game runs at a time).
if P.INTERP120:
    # Matches (patch60 "INTERP120 in matches", IE1 MLOG design; IE2 sites 2026-12-19): match process 0xB25F64 calls
    # the logic 0xAA6200 at 0xB25F8C (IE1 0xB84FF4 -> 0xB7B3AC), then the banners, 0xAA5B14 (duel command blink,
    # BLINK on its nop 0xAA5B64), 0xAA6D60 (touch ripples: RIPD 0xAA6EC8, RIPF 0xAA6EE0) and the render pass
    # 0xAA467C(proc, result). Replay ring (recorder 0xAFBB08, IE1 0xB63894): newest index mgr+0xC70 (IE1 +0xC1C),
    # ball records 0x2C at mgr+0xF48 (IE1 +0xEF4), players 22 x 0x20 per entry at mgr+0x1EC0 (copy of the first 0x20
    # bytes of [player+0xE8]; IE1 22 x 0x28 at +0x1E6C). Match camera 0x085664BC (IE1 0x08609BA8, found by the
    # identical readers 0xAEF0DC / 0xAF5F54 = IE1 0xB58C68 / 0xB5E9D8).
    _I2M = ["HMID", "HPIT", "HEX", "HEY", "HGX", "HGY", "HBB", "HMOD", "MARK", "MLOG2", "MLOGL", "MLOGS", "BLINK", "RIPD", "RIPF", "MLOG"] + (["FRAY", "FRAX", "FRBY", "FRBX", "WSPR", "WSPB", "LSCR", "LTIP2", "LTIP", "LSTART", "RIPR", "CNTA", "CNTB", "INTM", "BAN1", "BANE", "BANL", "BAN", "BANT", "INTD", "MATCHW", "INTRO", "STQ", "STD", "STA", "STB", "STF", "STE"] if P.M30 else [])
    _I2M = [_k for _k in _I2M if _k in P.HOOKS]
    _I2M = _I2M if ON and "MLOG" in P.HOOKS else []
    _I2 = ["ICOPY", "RESTN", "RESTI", "LERP", "MIDE", "MIDC", "MIDS", "MIDB", "MID", "FIELDI", "INPUTI", "SIZE", "EYE", "ANIM2", "ANIM", "SLIDE", "EV120B", "EV120"]
    _I2 = _I2 + _I2M                      # dependency order
    _I2_SITES = {"MID": (0xBF33F4, 0xEBFBFB40, "bl"), "FIELDI": (0xA4366C, 0xC3A00002, "blgt"),
                 "INPUTI": (0xBF2FBC, 0xE3540000, "bl"), "SIZE": (0xBF00BC, 0xEBF8C7E7, "bl"), "EYE": (0xBF3860, 0xEBF7E8BA, "bl"), "ANIM": (0xBF28FC, 0xE0010190, "bl"), "SLIDE": (0xA30EF4, 0xEB02E3D5, "bl"),
                 "MLOG": (0xB25F8C, 0xEBFE009B, "bl"),
                 "STA": (0x9EDB58, 0xE51FF004, "b"), "STB": (0x9EDB60, 0xE51FF004, "b"), "STE": (0x9ED478, 0xE51FF004, "b"), "STD": (0x9ED390, 0xE51FF004, "b"),
                 "BANT": (0xAE58F4, 0xE1A03000, "bl"), "INTRO": (0xA6180C, 0xEBFF3627, "bl"),
                 "BLINK": (0xAA5B64, 0xE320F000, "bl"), "RIPD": (0xAA6EC8, 0x12400001, "blne"),
                 "RIPF": (0xAA6EE0, 0xE2801001, "bl"),
                 "LSCR": (0xA1A2C8, 0xE58D0004, "bl"), "LSTART": (0xAA6E5C, 0xEB0080E4, "bl"), "RIPR": (0xAA6EEC, 0xE0870200, "bl"),
                 "CNTA": (0xAC8FE0, 0xE2800001, "bl"), "CNTB": (0xAC9004, 0xE2800001, "bl"),
                 # the pitch view 0xAC8940 (IE1 0xB383B8) and the setters it places things with
                 "HPIT": (0xAA470C, 0xEB00908B, "bl"), "HEX": (0xB0F6CC, 0xED800A07, "bl"), "HEY": (0xB0F6DC, 0xEDC00A08, "bl"),
                 "HGX": (0xB0FAE8, 0xED800A02, "bl"), "HGY": (0xB0FAF8, 0xEDC00A03, "bl"), "HBB": (0xA29D00, 0xEB0319E8, "bl"),
                 "WSPR": (0xA1B844, 0xEE105A10, "bl"), "WSPB": (0xA22350, 0xEE106A10, "bl"),
                 "FRAY": (0xA1B9DC, 0xED8D0A01, "bl"), "FRAX": (0xA1B9FC, 0xED8D0A00, "bl"), "FRBY": (0xA223E0, 0xED8D0A01, "bl"),
                 "FRBX": (0xA22400, 0xED8D0A00, "bl"),
                 "HMOD": (0xAEF0A8, 0xEB03F5D0, "bl")}
    _MGR1 = f"=0x{P.MGR:X}"
    # per cave: (IE1 text, IE2 text, expected count); every one must be found (patch60 is edited by other sessions)
    _I2_SUBS = {
        "MID": [("b 0xB5B5C8", "b 0xAF20FC", 1)], "MIDE": [("b 0xB5B5C8", "b 0xAF20FC", 1)],
        "MIDS": [("=0x86099E0", "=0x85662A8", 1)],
        "EYE": [("b 0xA8AA78", "b 0x9EDB50", 1)],
        "INPUTI": [("=0x861C714", "=0x8579D5E", 1), ("=0x861C738", "=0x8579D84", 2)],   # text window +0x3F6E, +0x3F94
        "SIZE": [("b 0xABA82C", "b 0xA22060", 1)], "SLIDE": [("b 0xB53198", "b 0xAE9E50", 1)],
        "HPIT": [("bl 0xB383B8", "bl 0xAC8940", 1)] + ([("=0x8609BA8", "=0x85664BC", 1), ("=0x8609BAC", "=0x85664C0", 1)] if P.M30 else []),
        "STQ": [(f"=0x{P.DELTA:X}", "=0x8566468", 1)],
        "BANL": [("add r6, r6, #0x48", "add r6, r6, #0x4C", 1)],
        "BAN": [("=0x08609B80", "=0x8566468", 1), ("=0x08614B14", "=0x8571E14", 1)],
        "INTRO": [("=0x08609B80", "=0x8566468", 1), ("=0xC34F04", "=0xC184A8", 1), ("=0xC346BC", "=0xC179E4", 1), ("0xAC6360", "0xA2F0B0", 1)]
                 + ([("=0xC34AE8", "=0xC17E88", 1)] if getattr(P, "INTRODLG", False) else []),
        "MATCHW": [("=0xC339B4", "=0xC169B4", 1), ("=0xC346BC", "=0xC179E4", 1)],
        "WSPR": [("=0x8609BA8", "=0x85664BC", 1)], "WSPB": [("=0x8609BA8", "=0x85664BC", 1)],
        "LSTART": [("and r5, r5, #15", "and r5, r4, #15", 1), ("b 0xB37378", "b 0xAC71F4", 1), ("ldr ip, [r7, #0x24]", "ldr ip, [r7, #0x28]", 1), ("cmp ip, r5", "cmp ip, r4", 1)],
        "LTIP": [("mov r6, r4 ", "mov r6, r5 ", 1), ("ldrb r0, [r6, #0x179]", "ldr r0, [r6, #0xEC]\n        ldrb r0, [r0, #0x85]", 1),
                 ("=0x8609BA8", "=0x85664BC", 1), ("b 0xB37378", "b 0xAC71F4", 1)],
        "LTIP2": [(_MGR1, "=0x857FAF8", 1), ("bl 0xA9C530", "bl 0x9FFBF0", 1), ("b 0xB37378", "b 0xAC71F4", 1)],
        "CNTA": [("=0x8609B80", "=0x8566468", 1), ("addne r1, r1, #1", "addne r0, r0, #1", 1), ("subeq r0, r0, #1", "subeq r3, r3, #1", 1)],
        "CNTB": [("=0x8609B80", "=0x8566468", 1)],
        "FRBY": [("#12]", "#4]", 2)], "FRBX": [("#8]", "#0]", 2)],
        "HBB": [("ble 0xB59FEC", "ble 0xAF04A8", 1), ("bl 0xB59FEC", "bl 0xAF04A8", 1)],
        "MLOG2": [(_MGR1, "=0x857FAF8", 1), ("#0xC1C]", "#0xC70]", 1)],
        "MLOGL": [(_MGR1, "=0x857FAF8", 1), ("#0xC1C]", "#0xC70]", 1), ("bl 0xB7B3AC", "bl 0xAA6200", 1)],
    }

    def _i2_src(name, src):
        for a, b, n in _I2_SUBS.get(name, []):
            assert src.count(a) == n, (name, a, src.count(a))
            src = src.replace(a, b)
        for k in _I2:
            src = src.replace(f"@@{k}@@", f"@@{k}_2@@")
        import re
        assert all(n.endswith("_2") and n[:-2] in _I2 for n in re.findall(r"@@(\w+)@@", src)), src
        # no IE1 address left (code.bin addresses and the bss words are shared)
        for x in ("B5B5C8", "86099E0", f"{P.CAM:X}", f"{P.MGR:X}", "B7B3AC", "C1C]", "B383B8", "B59FEC", "C121E0"):
            assert x not in src.upper(), (name, x)
        return src
    for _k in _I2:
        _a, _o, _how, _src = P.HOOKS[_k]
        HOOKS[_k + "_2"] = _I2_SITES.get(_k, (None, None, None)) + (_i2_src(_k, _src),)
    HOOKS["D2_2"] = _d2_2()
    # delta != 1 paths of AFADE / VM30: delta 0 on an S pass (HALF) does not step; on L passes the 30 Hz count rule
    # tests MASK (2 at 120, 1 at 60). Placed before AFADE / VM30 (they branch to these).
    # TFADE is the same for every other phase, matches included (until 2026-12-23 it had no such rule: 4 steps for one,
    # so the fades around duels and special moves took a quarter of their time).
    if "TFADE" in HOOKS and FADE60:
        _a, _o, _how, _src = HOOKS.pop("TFADE")
        _old = """        bne go
        ldr ip, =0x002B3AFC             @ VBlank count
        ldr r1, [ip]
        tst r1, #1
        bxne lr
"""
        assert _src.count(_old) == 1
        _src = _src.replace(_old, f"""        bhi go
        ldr ip, =0x{P.D2:X}
        ldrne r1, [ip, #0xC]            @ delta 0: HALF, a draw-only pass
        ldreq r1, [ip, #0x10]           @ delta 1: MASK
        ldreq ip, =0x002B3AFC
        ldreq ip, [ip]
        andeq r1, r1, ip
        cmp r1, #0
        bxne lr
""")
        HOOKS["TFADE"] = (_a, _o, _how, _src)
    if "AFADE" in HOOKS:
        _a, _o, _how, _src = HOOKS.pop("AFADE")
        for _old, _new in (("        cmp r1, #1\n        bne go\n", "        cmp r1, #1\n        bne @@AF0_2@@\n"),
                           ("        tst r1, #1\n", f"        ldr ip, =0x{_MASK:X}\n        ldr ip, [ip]\n        tst r1, ip\n")):
            assert _src.count(_old) == 1
            _src = _src.replace(_old, _new)
        HOOKS["AF0_2"] = (None, None, None, f"""
        cmp r1, #0
        bne 0xAEA7E0
        ldr ip, =0x{_HALF:X}
        ldr ip, [ip]                    @ HALF
        cmp ip, #0
        bxne lr
        b 0xAEA7E0
        .ltorg""")
        HOOKS["AFADE"] = (_a, _o, _how, _src)
    if "VM30" in HOOKS:
        _a, _o, _how, _src = HOOKS.pop("VM30")
        for _old, _new in (("        cmp r0, #1\n        bne store\n", "        cmp r0, #1\n        bne @@VM0_2@@\n"),
                           ("        tst r1, #1\n", f"        ldr r2, [ip, #0x{_MASK - ADVVB:X}]  @ MASK\n        tst r1, r2\n")):
            assert _src.count(_old) == 1
            _src = _src.replace(_old, _new)
        HOOKS["VM0_2"] = (None, None, None, f"""
        cmp r0, #0
        bne store
        ldr ip, =0x{_HALF:X}
        ldr ip, [ip]                    @ HALF
        cmp ip, #0
        bne 0xA50018                    @ the VM function's exit (returns 1: still running), no step
    store:
        ldr ip, =0x{VMD:X}
        str r0, [ip]
        mov r0, ip
        bx lr
        .ltorg""")
        HOOKS["VM30"] = (_a, _o, _how, _src)


REWRITES = {
    "EVENT3D": (0xB2F8E0, [0xE320F000, 0xEBFE4313, 0xE59F0068, 0xE320F000, 0xEBFF6762, 0xE3500000, 0xE320F000,
                           0x1A00000C, 0xE59F0038, 0xEBFF92A5, 0xE2401A01, 0xE2511011, 0x1A000003, 0xE8BD4070,
                           0xE3A01001, 0xE59F0034, 0xEAFF5914, 0xE8BD4070, 0xE3A01000, 0xE59F0024, 0xEAFF5910], """
        bl 0xAC0538
        ldr r0, [pc, #0x6C]
        bl 0xB09680
        cmp r0, #0
        bne 0xB2F934
        {EV3D_SPEED}
        bl {CAVE_EVENT3D}
        bne 0xB2F934
        ldr r0, [pc, #0x24]
        bl 0xB143A0
        sub r1, r0, #0x1000
        subs r1, r1, #0x11
        moveq r1, #1
        movne r1, #0
        ldr r0, [pc, #0x24]
        bl 0xB05D78"""),
}


def event3d_cave():
    """patch60's EVENT3D cave in code.bin (GATE cave + 0x2C)."""
    _, hooks, _ = P.layout()
    a, _, w = hooks["GATE"]
    off = (w & 0xFFFFFF) - ((w & 0x800000) << 1)
    return a + 8 + off * 4 + P.CAVE_OFFSETS["EVENT3D"][1]


_C2 = None


def _compact():
    global _C2
    if _C2 is None:
        import compact
        _C2 = compact.load(2)
    return _C2


_BLOCKS = []


def cro_blocks():
    if not _BLOCKS:
        C = _compact()
        _BLOCKS.extend(C.free_blocks())
    return _BLOCKS


if P.WIDE:          # the world's sprites at the sides of 16:9 (see WORLD_CULL1 in patch60)
    WORDS.update({
        0xAF1A34: (0xE2800010, 0xE2800040),
        0xAF1A38: (0xE3500E12, 0xE3500E18),
    })
if P.WIDEM:         # touches past the sides of the 320 px screen (see TOUCH_WORDS in patch60)
    WORDS.update({
        0xB26E94: (0xE1D510B0, 0xE1D510F0),         # CMainPlayScreenAction, touch held: ldrh -> ldrsh
        0xB26ED8: (0xE1D510B0, 0xE1D510F0),
        0xB26EE4: (0xE1D510B0, 0xE1D510F0),
        0xAA5294: (0xE3500000, 0xE3700001),         # last point: "< 0" -> "== -1"
        0xAA5298: (0xB2840038, 0x02840038),
        0xAA52A0: (0xB8800060, 0x08800060),
        0xB6016C: (0xE1D410B0, 0xE1D410F0),         # CMainPlayScreenFormation
        # sprites and marks past the sides of 4:3 (see CULL_WORDS1 in patch60)
        0xAEF0B0: (0xE0922000, 0xE2800030),
        0xAEF0B4: (0x4A000006, 0xE0922000),
        0xAEF0B8: (0xE3500C01, 0x52700F57),
        0xAEF0BC: (0xAA000004, 0x4A000004),
        0xA29094: (0xE3510000, 0xE3710028),
        0xA29098: (0xB3A01000, 0xB3E01027),
        0xA2909C: (0xE263CC01, 0xE263CF4A),
        0xA290A4: (0xB2631C01, 0xB2631F4A),
        0xA29B74: (0xE3500000, 0xE3700028),
        0xA29B78: (0xB3A00000, 0xB3E00027),
        0xA29B80: (0xE35000F0, 0xE3500F46),
        0xA29B84: (0xC3A000F0, 0xC3A00F46),
        0xA29EF8: (0xE3510000, 0xE3710028),
        0xA29EFC: (0xB3A01000, 0xB3E01027),
        0xA29F00: (0xE2623C01, 0xE2623F4A),
        0xA29F08: (0xB2621C01, 0xB2621F4A),
        0xA2A01C: (0xE3530000, 0xE3730028),
        0xA2A020: (0xB3A03000, 0xB3E03027),
        0xA2A024: (0xE262CC01, 0xE262CF4A),
        0xA2A02C: (0xB2623C01, 0xB2623F4A),
        0xA2A134: (0xE3530000, 0xE3730028),
        0xA2A138: (0xB3A03000, 0xB3E03027),
        0xA2A13C: (0xE262CC01, 0xE262CF4A),
        0xA2A144: (0xB2623C01, 0xB2623F4A),
    })


# Menus count updates in more places (pace_hooks): 30 a second in the original, 60 or 120 here.
# PULSE: the glow of the chosen row, `n = (n + 1) mod 15` (or 10, 30): address -> (n before, n after).
# DELAY: a held touch: count to 15 (or 7, 10, 30) updates, then a step every 5; address of the `cmp` -> (register, limit).
# HOLD: the same in one counter: address of its `+ 1` -> way out.
PULSE2 = {0xA86A0C: (0, 0), 0xB45BF4: (1, 1), 0xB7BA5C: (0, 0), 0xB92578: (0, 1), 0xBE9624: (2, 2)}
DELAY2 = {0xA6C784: (2, 15), 0xB45FB0: (2, 15), 0xB82104: (3, 15), 0xBAF3A0: (2, 15)}
HOLD2 = {0xBB972C: 0xBB97CC}
DELTA2 = 0x8566468


def pace_hooks(orig, delta, pulse, delay, hold):
    """-> hooks that make those counters take one step per 2 units of the engine's delta, as the fades. PACE: r4 = 1 on the
    updates that count, 0 on the others; it uses ip."""
    h = {"PACE": (None, None, None, f"""
        ldr ip, =0x{delta:X}
        ldr r4, [ip]
        cmp r4, #1
        movhi r4, #1
        bxhi lr
        """ + (f"""ldr ip, =0x{P.D2:X}
        ldrne r4, [ip, #0xC]            @ delta 0: HALF, a draw-only pass
        ldreq r4, [ip, #0x10]           @ delta 1: MASK
        ldreq ip, =0x{P.VBL_COUNT:X}
        ldreq ip, [ip]
        andeq r4, r4, ip
        cmp r4, #0
        moveq r4, #1
        movne r4, #0
        bx lr
        .ltorg""" if P.INTERP120 else f"""ldr ip, =0x{P.VBL_COUNT:X}
        ldr r4, [ip]
        mvn r4, r4
        and r4, r4, #1
        bx lr
        .ltorg"""))}
    for a, (r, q) in pulse.items():
        h[f"PU{a:X}"] = (a, orig(a), "bl", f"""
        push {{r4, ip, lr}}
        bl @@PACE@@
        add r{q}, r{r}, r4
        pop {{r4, ip, pc}}""")
    for a, (r, k) in delay.items():
        h[f"DE{a:X}"] = (a, orig(a), "bl", f"""
        push {{r4, ip, lr}}
        bl @@PACE@@
        cmp r4, #0
        subeq r{r}, r{r}, #1            @ the game adds 1, stores it and leaves
        cmp r{r}, #{k}
        pop {{r4, ip, pc}}""")
    for a, out in hold.items():
        h[f"HO{a:X}"] = (a, orig(a), "b", f"""
        push {{r4, ip, lr}}
        bl @@PACE@@
        cmp r4, #0
        pop {{r4, ip, lr}}
        beq 0x{out:X}
        add r0, r0, #1
        b 0x{a + 4:X}""")
    return h


def hooks_all():
    h = dict(HOOKS)
    for n, (a, o, c, i) in DEC_SITES.items():
        h[n] = (a, o, "bl" + c, f"""
        ldr ip, =0x{DEC:X}
        ldr ip, [ip]
        {i}
        bx lr
        .ltorg""")
    return h


def _cached(name, fn):
    """fn() -> {addr: (orig, new)}, cached in out/ie123/ie2_match.<name>.json, keyed by the sources' mtimes
    (patch60's IE1 compaction takes minutes, IE2's ~30 s)."""
    import json
    here = os.path.dirname(os.path.abspath(__file__))
    key = "|".join(f"{os.path.getmtime(os.path.join(here, f))}" for f in
                   ("ie2_match.py", "ie2_field.py", "compact.py", "patch60.py", "hook.py"))
    key += "|" + os.environ.get("IE2_ONLY", "") + "|" + str(ON) + "|" + str(P.LIVE60) + "|" + str(FADE60) + "|" + str(CAM3D) + "|" + str(VM30) + "|" + str(P.TEXTW) + "|" + str(P.FINE120) + "|" + str(P.INTERP120) + "|" + str(P.HZ120) + "|" + str(P.M30) + ("|wide" if P.WIDE else "")
    key += "|" + ",".join(f"{k}={v}" for k, v in sorted(os.environ.items()) if k.startswith("IE_") and k not in ("IE_MOD_OUT", "IE_SAVESRC", "IE_SAVEDIR"))
    cache = os.path.join(here, "..", "..", "..", "out", "ie123", f"ie2_match.{name}.json")
    try:
        c = json.load(open(cache))
        if c["key"] == key:
            return {int(a): tuple(v) for a, v in c["p"].items()}
    except (OSError, ValueError, KeyError):
        pass
    p = fn()
    with open(f"{cache}.{os.getpid()}", "w") as f:       # (builds with other options may run at the same time)
        json.dump({"key": key, "p": p}, f)
    os.replace(f"{cache}.{os.getpid()}", cache)
    return p


def patches():
    """-> {addr: (orig, new)} inside ina_main2 (match only)."""
    return _cached("cro", _patches) if ON else {}


def bench_patches():
    """-> every word for an IE2 bench state: patch60's code.bin part, ie2_field, and the match words."""
    def f():
        import ie2_field
        p = ie2_field.code_patches()
        p.update(ie2_field.cro_patches())
        p.update(patches())
        return p
    return _cached("bench", f)


def place(C, blocks, hooks, entries, pinned, game="IE2"):
    """Caves of `hooks` into the free blocks of CRO `C` (a compact.py instance). -> ({addr: (orig, new)}, {cave: address})"""
    taken, used, start, p = set(), set(), {}, {}
    for name, (addr, orig, how, src) in hooks.items():
        for k, v in start.items():              # caves reached from other caves (@@name@@, placed earlier)
            src = src.replace(f"@@{k}@@", f"0x{v:X}")
        size = len(assemble(blocks[-1][0], src))          # a cave's size does not depend on its address
        for blk in blocks:
            if blk[0] in taken or (blk[2], blk[3]) in used or any(blk[2] <= x < blk[3] for x in pinned):
                continue
            if 4 * size > blk[1] - blk[0]:
                continue
            words = assemble(blk[0], src)
            if max(words) + 4 <= blk[1]:
                taken.add(blk[0])
                used.add((blk[2], blk[3]))
                break
        else:
            avail = {}                          # over several blocks, one per packed function (120 build only)
            for b in blocks:
                if b[1] - b[0] >= 32 and b[0] not in taken and (b[2], b[3]) not in used \
                        and not any(b[2] <= x < b[3] for x in pinned):
                    avail = {k: v for k, v in avail.items() if v[2] != b[2]}
                    avail[b[0], b[1]] = b
            got = split(src, avail) if P.INTERP120 else None
            if not got and P.INTERP120:         # last, as in patch60.layout(): the other blocks of functions already packed, and
                for b in blocks:                # what is left at the end of the blocks taken (the 16:9 builds need it)
                    if any(b[2] <= x < b[3] for x in pinned):
                        continue
                    lo = b[0]
                    if lo in taken:
                        lo = max([w for w in p if b[0] <= w < b[1]] or [b[1]]) + 4
                    if b[1] - lo >= 24 and lo not in taken:
                        avail[lo, b[1]] = b
                got = split(src, avail)
            if not got:
                raise SystemExit(f"no room for {game} cave {name}")
            words, at, blks = got
            for b in blks:
                taken.add(b[0])
                used.add((avail[b][2], avail[b][3]))
            blk = [at]
        start[name] = blk[0]
        for a, w in words.items():
            p[a] = (None, w)
        if addr is not None:                    # addr None: reached only from other caves
            p[addr] = (orig, branch(P.OPS[how], addr, blk[0]))
    for name, (addr, orig, how, cave, off) in entries.items():
        p[addr] = (orig, branch(P.OPS[how], addr, start[cave] + off))
    comp = {}
    for lo, hi in used:
        comp.update(C.compact(lo, hi)[0])
    for a, v in p.items():
        if v[0] is None:
            comp_o = comp.get(a, (C.w(a), None))[0]
            p[a] = (comp_o, v[1])
    for a, v in comp.items():
        p.setdefault(a, v)
    return p, start


def _patches():
    only = set(filter(None, os.environ.get("IE2_ONLY", "").split(",")))   # bisect: only these hooks/words groups
    C = _compact()
    hooks = hooks_all()
    if P.MENU60 and os.environ.get("IE_PACE", "1") == "1":      # IE_PACE=0: menu counters once per update, as before
        hooks.update(pace_hooks(C.w, DELTA2, PULSE2, DELAY2, HOLD2))
    if only:
        hooks = {k: v for k, v in hooks.items() if k in only}
        globals()["ENTRIES"] = {k: v for k, v in ENTRIES.items() if v[3] in hooks}
    pinned = ([a for a, *_ in hooks.values() if a is not None] + [a for a, *_ in ENTRIES.values()] + list(WORDS)
              + [a + 4 * i for a, o, _ in REWRITES.values() for i in range(len(o))])
    p, start = place(C, cro_blocks(), hooks, ENTRIES, pinned)
    if not only or "WORDS" in only:
        p.update(WORDS)
    if P.M30:                   # as 0xB5C790 in IE1
        p[0xAF3918] = (0xE1A00620, 0xE2800B02)
        p[0xAF391C] = (0xE1A00600, 0xE12FFF1E)
    cave = start["EV120_2"] if P.INTERP120 and "EV120_2" in start else event3d_cave()
    for name, (addr, origs, src) in REWRITES.items():
        if only and name not in only:
            continue
        words = assemble(addr, src.format(CAVE_EVENT3D=f"0x{cave:X}", EV3D_SPEED=_EV3D_CAM if CAM3D else _EV3D_ENTRY))
        assert len(words) == len(origs), f"rewrite {name}: {len(words)} words"
        for i, o in enumerate(origs):
            p[addr + 4 * i] = (o, words[addr + 4 * i])
    return p


def apply(emu, check=True):
    """Bench: IE2 field + match words (and patch60's code.bin part), right after loading an IE2 state."""
    p = bench_patches()
    if check:
        bad = [f"{a:08X}" for a, (o, _) in p.items() if o and emu.read(a) != o]
        assert not bad, "unexpected original words at " + " ".join(bad[:20])
    for a, (_, n) in p.items():
        emu.write(a, n, 4)
    emu.write(P.FLAG, 0, 4)


if __name__ == "__main__":
    for a, (o, n) in sorted(patches().items()):
        print(f"{a:08X} {o:08X} -> {n:08X}")
