"""IE3 (ina_main3ogre.cro, all three versions of the third game) at 60 and 120: port of the IE2 patch.

One CRO serves Spark, Bomber and The Ogre (seen in RAM for the three), mapped at 0x00939000: it overlaps the ranges of
IE1 and IE2, so never apply its words to a state of another game.

The caves are ie2_match's (after its build options), with every IE2 address translated by align3.py (alignment of both
CROs) plus MANUAL below; an address without translation stops the build. Where the code differs, IE3 has its own cave.
Differences worth knowing:
- the screen fader's step (0xAA2D94) is called by the dispatchers as well as by the managers' second method, so the
  rule for 60/120 sits in the step itself (FADE3), not at each call;
- the adventure dispatcher 0xA287A0 keeps r1 in r5;
- the main loop forces delta = 2 in one kind of scene (0xBC84B0): here at most 2;
- the match manager is an object on the heap ([0x87EB0FC]), not a fixed address.

Default 60 build: field, menus. Matches run at the original 30 unless the interpolated 120 mode is on.

    from ie3 import apply; apply(emu)       # bench, right after loading an IE3 state
    ie3.py                                   # list words
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch60 as P  # noqa: E402
import ie2_field as F2  # noqa: E402
import ie2_match as M2  # noqa: E402

M3 = (0x00939000, 0x00C8B000)   # ina_main3ogre.cro as mapped
DELTA3 = 0x87EB378
FLAG = P.FLAG
ON = os.environ.get("IE_IE3", "1") == "1"
VBL = 0x2B3AFC
MATCHES = os.environ.get("IE_IE3MATCH", "1") == "1" and P.M30

# IE2 -> IE3 where the alignment has no answer (read by hand)
MANUAL = {
    0x8579D5E: 0x880023A, 0x8579D84: 0x8800260,     # text window 0x87FB378: +0x4EC2 pressed, +0x4EE8 touched
    0xA4366C: 0x97EF0C,                             # field update, steps
    0xA50018: 0x98164C,                             # script VM, exit
    0xBF3860: 0xBC7F00,                             # 3D slider test
    0xAE34DC: 0xA9B954,
    0xA2F0B0: 0x964DAC,
    # matches: sites, routines and data
    0xA29D00: 0x95E610, 0xAA5B64: 0x9F42A8, 0xAA6280: 0x9F4AD8, 0xAC8FE0: 0xA78510, 0xAC9004: 0xA78538,
    0xB25FFC: 0xA05C2C, 0xB05F10: 0xA428A4, 0xC17E88: 0xBF93F4,
    0x8571E14: 0x87F7790, 0x85664BC: 0x87EB3DC, 0x85664C0: 0x87EB3E0,
    0xC179E4: 0xBF8D70,                             # vt CMainPlayScreen of the look at the teams (align3 gives 0xBF726C, another class)
    0x857FAF8: 0x87EB0FC,                           # the match manager: here a POINTER to it (see MATCH_SUBS)
}


def _map():
    import align3
    code, data = align3.load()

    def f(a):
        if a in MANUAL:
            return MANUAL[a]
        if a in code:
            return code[a]
        if a in data:
            return data[a][0][0]
        raise SystemExit(f"ie3: IE2 address {a:X} has no IE3 translation")
    return f


def _orig(a):
    C = _compact()
    return C.w(a)


_C3 = None


def _compact():
    global _C3
    if _C3 is None:
        import compact
        _C3 = compact.load(3)
    return _C3


# caves taken from ie2_match as they are (addresses translated), by build
FIELD120 = ["ICOPY_2", "RESTN_2", "RESTI_2", "LERP_2", "MIDE_2", "MIDC_2", "MIDS_2", "MIDB_2", "MID_2", "FIELDI_2", "INPUTI_2",
            "SIZE_2", "EYE_2", "SLIDE_2", "STQ_2", "STD_2", "STA_2", "STB_2", "STF_2", "STE_2", "FADEW_2", "D2E_2", "D2N_2",
            "D2M_2", "D2C_2", "D2B_2", "D2_2"]
COMMON = ["VM0_2", "VM30"]
# matches, only in the interpolated 120 mode: the original logic at 30 and pictures in between (IE2's M30 set)
MATCH120 = ["TAIL", "MSTATE", "R_BANNER", "EV120B_2", "EV120_2", "HMID_2", "HPIT_2", "HEX_2", "HEY_2", "HGX_2", "HGY_2",
            "HBB_2", "HMOD_2", "MARK_2", "MLOG2_2", "MLOGL_2", "MLOGS_2", "BLINK_2", "RIPD_2", "RIPF_2", "MLOG_2", "FRAY_2",
            "FRAX_2", "FRBY_2", "FRBX_2", "WSPR_2", "WSPB_2", "LSCR_2", "LTIP2_2", "LTIP_2", "LSTART_2", "RIPR_2", "CNTA_2",
            "CNTB_2", "INTM_2", "BAN1_2", "BANE_2", "BANL_2", "BAN_2", "BANT_2", "INTD_2", "INTRO_2"]
# what differs from IE2 (text of the cave before its addresses are translated; each must be found once)
MATCH_SUBS = {
    # manager behind a pointer; newest replay-ring entry +0xC70 -> +0x1E8 (recorder 0xAB0514)
    "MLOG2_2": [("ldr r3, [r2, #0xC70]", "ldr r2, [r2]\n        ldr r3, [r2, #0x1E8]")],
    "MLOGL_2": [("ldr r4, [r4, #0xC70]", "ldr r4, [r4]\n        ldr r4, [r4, #0x1E8]")],
    "LTIP2_2": [("ldr r0, =0x857FAF8", "ldr r0, =0x857FAF8\n        ldr r0, [r0]")],
    "LTIP_2": [("ldr r0, [r6, #0xEC]", "ldr r0, [r6, #0x88]")],                 # the player's work block
    "LSTART_2": [("ldr ip, [r7, #0x28]", "ldr ip, [r7, #0x30]")],               # process: whose line is being drawn
    "CNTA_2": [("addne r0, r0, #1", "addne r2, r2, #1")],                       # the index is in r2 here
}
# 3D events (special moves, stadium): end of the update 0xA1DA40, as ie2_match.REWRITES["EVENT3D"]; IE3 runs two match
# routines there instead of one. r4 = the camera player [0x87EB220].
EVENT3D = (0xA1DA40, 27, """
        bl 0xA6B384
        ldr r0, [pc, #0x84]             @ 0xA1DAD0: manager
        ldr r0, [r0]
        bl 0xAA9314
        cmp r0, #0
        bne 0xA1DAAC
        {CAM}
        bl {CAVE}
        bne 0xA1DAAC
        ldr r0, [pc, #0x38]             @ 0xA1DAB8: 0x87F8CC4
        bl 0xAC0B38
        sub r1, r0, #0x1000
        subs r1, r1, #0x11
        moveq r1, #1
        movne r1, #0
        ldr r4, [pc, #0x38]             @ 0xA1DAD0
        ldr r0, [r4]
        bl 0xA42700
        ldr r0, [r4]
        mov r1, #1
        pop {{r4, r5, r6, lr}}
        b 0xA42860""")

HOOKS = {}
WORDS = {
    0xBC8554: (0x8A000047, 0xEA000047),     # main loop: allow delta = 1 (bhi -> b)
    # scene with delta forced to 2 (0xBC84B0): min(delta, 2), and its mark set as before
    0xBC84B4: (0xE5D01000, 0xE3A01001),     # mov r1, #1
    0xBC84B8: (0xE3510000, 0xE5C01000),     # strb r1, [r0]
    0xBC84BC: (0x03A01001, 0xE5950000),     # ldr r0, [r5]
    0xBC84C0: (0x05C01000, 0xE3500002),     # cmp r0, #2
    0xBC84C4: (0xE3A00002, 0xC3A00002),     # movgt r0, #2
    # field walk, both paths, and the "stuck" test (ie2_field)
    0x97EA7C: (0xE1560000, 0xE15600C0),
    0x97EA80: (0xC1A06000, 0xC1A060C0),
    0x97DFE4: (0xE1560000, 0xE15600C0),
    0x97DFE8: (0xC1A06000, 0xC1A060C0),
    0xA9B950: (0xE35B0000, 0xE1A00080),
    0xA9B954: (0xE320F000, 0xE35B0000),
}
if P.INTERP120:
    WORDS[0x969FEC] = (0x9A00000B, 0x9A000012)      # hops in a scene end at once with 0 steps, as 0xAC9A7C in patch60
    WORDS[0xA29B94] = (0xE3500000, 0xE3700001)      # encounter dice: the timer (even) fires at -2; steps of 1 fired it at -1, every 61 instead of 62
if P.MENU60:
    WORDS.update({  # auto-repeat in real time, as patch60's: counter += delta, fires above 33 (was +1 per
        # update, above 16), then from 26 + delta: first repeat after 34 refreshes, then every 8
        0xBC76A4: (0xE3A0700E, 0xE515600E),     # ldr r6, [r5, #-0xE] (delta 0x87EB378; r5 = 0x87EB386)
        0xBC76A8: (0xE0606800, 0xE286701A),     # add r7, r6, #26
        0xBC76C4: (0xE35B0010, 0xE35B0021),     # cmp fp, #0x21
        0xBC76D4: (0x928BB001, 0x908BB006),     # addls fp, fp, r6
        0xBC76FC: (0xE0060080, 0xE1A00080),     # lsl r0, r0, #1
    })
# main screens of the adventure phase with the gate open: the classes of ie2_match.ADV_VT2 plus IE3's own menus
ADV_VT3 = [
    0xBF8420,                                       # CMainAdventureScreenMap
    0xBF6A98, 0xBF6BAC, 0xBF708C, 0xBF7104,         # MenuScreen Item, Shop, Equip, Minna
    0xBF782C, 0xBF78B0, 0xBF7928, 0xBF7F98,         # Binder, Emblem, Tokkun, Uniform
    0xBF8498, 0xBF8A64, 0xBF8B6C, 0xBF8BE4,         # Waza_den, EnterName, Formation, GlobalMap
    0xBF999C, 0xBF9A14, 0xBF9A8C, 0xBF9B04,         # CharaSelect, EmblemCheck, HenseiStory, ReplaceUnit
    0xBF9B7C, 0xBFA690, 0xBFA7F8, 0xBFAF2C,         # SelectField, HenseiTsushin, SpecialCommand, TokkunCharaSelect
    0xBF6B10, 0xBF7AB8, 0xBF82B0, 0xBFA408, 0xBFA984, 0xBFAA2C,     # Save (+ vtables sharing its GetName)
    0xBF92E0, 0xBFB274,                             # WazaBinder, Waza_denCharaSelect (IE3)
]


# 16:9 (IE_WIDE): vtables of the map screen, of the map and of the pause menu's team panel; count of open menu windows
VT_WORLD3 = (0xBF8420, 0xBF6CC0, 0xBF9F54)
MENUS3 = 0x8823FF4
if P.WIDE:              # the world's sprites at the sides of 16:9 (WORLD_CULL1 in patch60)
    WORDS.update({
        0xAABA00: (0xE2800010, 0xE2800040),
        0xAABA04: (0xE3500E12, 0xE3500E18),
    })
if P.WIDEM:             # matches in 16:9: the words of ie2_match (see TOUCH_WORDS and CULL_WORDS1 in patch60)
    WORDS.update({
        0xA06CA0: (0xE1D510B0, 0xE1D510F0),         # CMainPlayScreenAction: touch, touch held, and the point kept
        0xA06CE8: (0xE1D510B0, 0xE1D510F0),
        0xA06D00: (0xE1D510B0, 0xE1D510F0),
        0x9F39A4: (0xE3500000, 0xE3700001),         # last point: "< 0" -> "== -1"
        0x9F39A8: (0xB2840040, 0x02840040),
        0x9F39B0: (0xB8800060, 0x08800060),
        0xAE6DD4: (0xE1D410B0, 0xE1D410F0),         # CMainPlayScreenFormation, and its last point
        0xAE211C: (0xE3500000, 0xE3700001),
        0xAE2120: (0xB2840020, 0x02840020),
        0xAE2128: (0xB88000A0, 0x088000A0),
        # The banner of a street match waits at tile 32 (x 256, just outside 4:3) and shows in the corner for 7 pictures of the fade: tile 64
        0xAE30F0: (0xE3A0E020, 0xE3A0E040),
        0xAE3188: (0xE3A0C020, 0xE3A0C040),
        0xAE320C: (0xE3A0B020, 0xE3A0B040),
        0xAE34C4: (0xE3A0B020, 0xE3A0B040),
        0xAE3630: (0xE3A0C020, 0xE3A0C040),
        0xAA8F1C: (0xE0922000, 0xE2800030),         # sprites past the sides of 4:3
        0xAA8F20: (0x4A000006, 0xE0922000),
        0xAA8F24: (0xE3500C01, 0x52700F57),
        0xAA8F28: (0xAA000004, 0x4A000004),
        0x95D398: (0xE3510000, 0xE3710028),         # marks over a player, arrows to those out of sight
        0x95D39C: (0xB3A01000, 0xB3E01027),
        0x95D3A0: (0xE263CC01, 0xE263CF4A),
        0x95D3A8: (0xB2631C01, 0xB2631F4A),
        0x95E524: (0xE3500000, 0xE3700028),
        0x95E528: (0xB3A00000, 0xB3E00027),
        0x95E530: (0xE35000F0, 0xE3500F46),
        0x95E534: (0xC3A000F0, 0xC3A00F46),
        0x95E8D4: (0xE3530000, 0xE3730028),
        0x95E8D8: (0xB3A03000, 0xB3E03027),
        0x95E8DC: (0xE26C7C01, 0xE26C7F4A),
        0x95E8E4: (0xB26C3C01, 0xB26C3F4A),
        0x95EA04: (0xE3530000, 0xE3730028),
        0x95EA08: (0xB3A03000, 0xB3E03027),
        0x95EA0C: (0xE2612C01, 0xE2612F4A),
        0x95EA14: (0xB2613C01, 0xB2613F4A),
        0x95EB8C: (0xE3510000, 0xE3710028),
        0x95EB90: (0xB3A01000, 0xB3E01027),
        0x95EB94: (0xE2623C01, 0xE2623F4A),
        0x95EB9C: (0xB2621C01, 0xB2621F4A),
    })


# Menu counters at the original pace, see PULSE2 in ie2_match
PULSE3 = {0x9CF244: (0, 2), 0xAC7D50: (0, 0), 0xB130C0: (1, 3), 0xB367A4: (0, 1), 0xB99D74: (2, 2)}
DELAY3 = {0x9ADE58: (2, 15), 0x9B01D8: (0, 30), 0x9B0C28: (0, 30), 0x9B1DD4: (0, 30), 0x9CF89C: (2, 7), 0xAC8290: (2, 15),
          0xB18B08: (3, 15), 0xB42C0C: (0, 10), 0xB570F0: (0, 15)}
HOLD3 = {0xB5BB44: 0xB5BC2C}


def _build_hooks():
    if P.MENU60 and os.environ.get("IE_PACE", "1") == "1":
        HOOKS.update(M2.pace_hooks(_orig, DELTA3, PULSE3, DELAY3, HOLD3))
    if P.MENU60:
        t = [v - 0xBF0000 for v in ADV_VT3] + [0, 0]
        HOOKS["ADVT3"] = (None, None, None, "\n        .word " + ", ".join(
            f"0x{t[i] | t[i + 1] << 16:X}" for i in range(0, len(t) - 1, 2)))
        if P.WIDE:                      # the overworld in 16:9: tells the emulator when it is on (see WORLD in patch60); before ADV3, which goes there
            src = P.world_text(*VT_WORLD3, MENUS3, 0)
            tail = "cmp r1, #0                      @ ADV's moved instruction\n        b 0x0\n"
            assert src.count(tail) == 1
            menu = f"ldreq r3, =0x{P.WORLD:X}"      # under the team panel: another word that is never 0, by which LABT knows IE3
            assert src.count(menu) == 1
            src = src.replace(menu, f"ldreq r3, =0x{VBL:X}")
            HOOKS["WORLD_3"] = (None, None, None, src.replace(tail, "movs r5, r1\n        bx lr\n"))
        out = "b @@WORLD_3@@" if P.WIDE else "movs r5, r1\n        bx lr"
        HOOKS["ADV3"] = (0xA287A4, 0xE1B05001, "bl", f"""
        ldr ip, =0x{VBL:X}              @ stamp ADVVB (VM30 runs at 30 only in the adventure phase)
        ldr r2, [ip]
        ldr ip, =0x{M2.ADVVB:X}
        str r2, [ip]
        ldr r2, [r0, #0x2C]             @ main screen
        cmp r2, #0
        beq done
        ldr r2, [r2]
        ldr ip, =@@ADVT3@@
        sub r2, r2, #0xBF0000
    next:
        ldrh r3, [ip], #2
        cmp r3, #0
        beq done
        cmp r3, r2
        bne next
        ldr ip, =0x{FLAG:X}
        mov r2, #2
        str r2, [ip]{P.ADVFINE}
    done:
        {out}
        .ltorg""")
    if P.FADE60:
        HOOKS["FADE3"] = (0xAA2D94, 0xE59F117C, "b", f"""
        ldr ip, =0x{DELTA3:X}
        ldr r1, [ip]
        cmp r1, #1
        """ + (f"""bhi go
        ldr ip, =0x{P.D2:X}
        ldrne r1, [ip, #0xC]            @ delta 0: HALF, a draw-only pass
        ldreq r1, [ip, #0x10]           @ delta 1: MASK
        ldreq ip, =0x{VBL:X}
        ldreq ip, [ip]
        andeq r1, r1, ip
        cmp r1, #0
        bxne lr""" if P.INTERP120 else f"""bne go
        ldr ip, =0x{VBL:X}
        ldr r1, [ip]
        tst r1, #1
        bxne lr""") + """
    go:
        ldr r1, =0x8811080
        b 0xAA2D98
        .ltorg""")
    names = (FIELD120 + ((["MATCHW_2"] if P.WIDEM else []) + MATCH120 if MATCHES else []) if P.INTERP120 else []) + [n for n in COMMON if n in M2.HOOKS]
    f = _map()
    for n in names:
        a, o, how, src = M2.HOOKS[n]
        src = re.sub(r"@ .*", "", src)
        for old, new in MATCH_SUBS.get(n, []):
            assert src.count(old) == 1, (n, old)
            src = src.replace(old, new)
        src = re.sub(r"0x([0-9A-Fa-f]{6,8})\b", lambda m: f"0x{f(int(m[1], 16)):X}"
                     if F2.M2[0] <= int(m[1], 16) < F2.M2[1] or 0x8560000 <= int(m[1], 16) < 0x8700000 else m[0], src)
        if a is not None:
            a = f(a)
            o = _orig(a)
        HOOKS[n] = (a, o, how, src)
    if "VM30" in HOOKS:
        # Two more copies of the script VM's per-update function (IE2 has them too: 0xA54A90, 0xA560AC, never seen running
        # there): the field scenes of IE3 run on the first one. Exits: 0x992390, and 0x996D8C with r0 = 1 (still running).
        HOOKS["VMX_3"] = (None, None, None, """
        mov r0, #1
        b 0x996D8C""")
        for t, site, out in (("B", 0x992270, "0x992390"), ("C", 0x996D20, "@@VMX_3@@")):
            for n in ("VM0_2", "VM30"):
                if n in HOOKS:
                    _, _, how, src = HOOKS[n]
                    assert src.count("0x98164C") == 1
                    HOOKS[n + t] = (site if n == "VM30" else None, _orig(site) if n == "VM30" else None, how,
                                    src.replace("0x98164C", out).replace("@@VM0_2@@", f"@@VM0_2{t}@@"))
    if P.INTERP120:
        # 0xBA8A78: the flags of `cmp r1, #0` (steps) are used after the multiplication, and r2 is not loaded yet
        HOOKS["ANIM2_3"] = (None, None, None, """
        mul r1, r0, r1
        subs r3, r3, #1                 @ only on an L pass (HALF, 1 update) that moves
        bne out
        cmp r1, #0
        ble out
        ldr r3, [r4, #0x34]             @ end frame
        add ip, r1, r2
        cmp ip, r3
        bge out
        sub r1, r1, r0, asr #1
        ldr ip, =0x5AA5
        strh ip, [r4, #0x42]
    out:
        cmp r4, r4                      @ not "lt"
        bx lr
        .ltorg""")
        HOOKS["ANIM_3"] = (0xBA8A78, 0xE0010190, "bl", f"""
        mullt r1, r0, r1
        bxlt lr
        ldr ip, =0x{P.D2:X}
        ldr r3, [ip, #0xC]              @ HALF
        cmp r3, #0
        ldrne r3, [ip]                  @ updates this pass
        ldrh ip, [r4, #0x42]
        eor ip, ip, #0x5A00
        eors ip, ip, #0xA5              @ eq: half a step is held
        mov ip, #0
        streqh ip, [r4, #0x42]
        ldr r2, [r4, #0x24]
        addeq r2, r2, r0, asr #1        @ whatever this pass is, first give it back
        streq r2, [r4, #0x24]
        b @@ANIM2_3@@
        .ltorg""")
    elif not P.FINE120:
        HOOKS["FIELD3"] = (0x97EF0C, 0xC3A00002, "blgt", None)      # patch60's FIELD cave in code.bin


def _patches():
    if not HOOKS:
        _build_hooks()
    only = set(filter(None, os.environ.get("IE3_ONLY", "").split(",")))
    C = _compact()
    hooks = {k: v for k, v in HOOKS.items() if v[3] is not None and (not only or k in only)}
    pinned = [v[0] for v in HOOKS.values() if v[0]] + list(WORDS)
    p, start = M2.place(C, C.free_blocks(), hooks, {}, pinned, "IE3")
    if "FIELD3" in HOOKS:
        a, o, how, _ = HOOKS["FIELD3"]
        p[a] = (o, P.branch(P.OPS[how], a, F2.field_cave()))
    if "EV120_2" in start:
        a, n, src = EVENT3D
        w = P.assemble(a, src.format(CAM=M2._EV3D_CAM, CAVE=f"0x{start['EV120_2']:X}"))
        assert len(w) == n, len(w)
        lits = [C.w(x + 8 + (w[x] & 0xFFF)) for x in sorted(w) if w[x] & 0x0FFF0000 == 0x059F0000]
        assert lits == [0x87EB0FC, 0x87F8CC4, 0x87EB0FC], [hex(v) for v in lits]
        p.update({x: (C.w(x), w[x]) for x in w})
    if not only or "WORDS" in only:
        p.update(WORDS)
    for a, (o, _) in p.items():
        assert o == C.w(a), f"IE3 {a:X}: expected {o:08X}, the dump has {C.w(a):08X}"
    return p


def patches():
    """-> {addr: (orig, new)} inside ina_main3ogre."""
    if not ON:
        return {}
    return _patches()


def bench_patches():
    p = F2.code_patches()
    p.update(patches())
    return p


def apply(emu, check=True):
    p = bench_patches()
    if check:
        bad = [f"{a:08X}" for a, (o, _) in p.items() if o and emu.read(a) != o]
        assert not bad, "unexpected original words at " + " ".join(bad[:20])
    for a, (_, n) in p.items():
        emu.write(a, n, 4)
    emu.write(FLAG, 0, 4)


if __name__ == "__main__":
    p = patches()
    for a, (o, n) in sorted(p.items()):
        print(f"{a:08X} {o:08X} -> {n:08X}")
