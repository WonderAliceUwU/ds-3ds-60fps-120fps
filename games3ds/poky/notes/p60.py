"""60 fps patch for Pokemon Y v1.0 (0004000000055E00): hooks and caves.

The engine has a native 60 Hz mode (menus use it); field and battle ask for 30 Hz. VBL (once per main loop)
turns every "30 please" into 60 while a module marked by this mod (MAGIC in its header) is loaded, and sets
BOOST. While BOOST is set every fixed per-update step below is halved, doubled or run on every other update.
Ideas and most hook sites come from Omega Ruby (games3ds/oras), found here by pattern.

HOOKS: name -> (module, address or CRO file offset, original word, how, cave source)
  how: "bl"/"b" replace the instruction; "word" = an import word (the thunk before it becomes `b cave`).
    layout() -> {module: {addr: word}}      apply(emu) writes it all into a bench emulator after load_state
"""
import functools, os, re, struct, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../..")
PRE = os.environ.get("ARM_NONE_EABI", "/opt/homebrew/bin/arm-none-eabi-")
VARS = 0x00660F00                     # page tail after code.bin's BSS (ends 0x660918)
CNT, WANT, BOOST = VARS, VARS + 4, VARS + 5
DSP, HALF = VARS + 6, VARS + 7
SYSP = VARS + 8                       # the frame system object, for the bench
CUTF, CUTLR, CUTN, CUTV = VARS + 0x10, VARS + 0x14, VARS + 0x18, VARS + 0x1C
MAGIC = 0x30365059                    # "YP60", at CRO+0x7C (end of the header hashes, which Azahar ignores)
CRS_PTR = 0x005D0E88                  # static pointer to the CRS: head of the loaded CRO list (+0x88 next, +0x84 name, +0x90 size)
# cave space: zero padding after each text segment; code.bin also has the padding after rodata
GAP = {"code": [(0x0053BEDC, 0x0053C000), (0x005A5A44, 0x005A6000)], "DllField": [(0xED0A4, 0xEE000)],
       "DllBattle": [(0xCD37C, 0xCE000)], "DllSequence": [(0x1144C, 0x12000)]}

GATE = f"""
    ldr   ip, ={BOOST:#x}
    ldrb  ip, [ip]
    cmp   ip, #1
"""                                   # eq = boosted
ODD = f"""
    bne   8f
    ldr   ip, ={CNT:#x}
    ldr   ip, [ip]
    tst   ip, #1
    b     9f
8:  cmp   ip, ip
9:
"""                                   # after GATE: eq = do the per-update work, ne = skip it (odd update)

def half(load, reg, tmp):             # `load` then reg * 0.5; tmp is saved
    return load + GATE + f"""
    bxne  lr
    vpush {{{tmp}}}
    vldr  {tmp}, half
    vmul.f32 {reg}, {reg}, {tmp}
    vpop  {{{tmp}}}
    bx    lr
"""
def every2(op):                       # a conditional-on-eq version of `op` runs on even updates only
    return GATE + ODD + f"""
    {op}
    bx    lr
"""
def dbl(op, reg, lim=None):           # reg doubled when boosted, stored by op through ip
    return GATE + f"""
    mov   ip, {reg}
    lsleq ip, ip, #1
""" + (f"    cmp   ip, #{lim}\n    movgt ip, #{lim}\n" if lim else "") + f"""
    {op}
    bx    lr
"""
def fconst(reg, a, b):
    return GATE + f"""
    vldrne {reg}, 1f
    vldreq {reg}, 2f
    bx    lr
1:  .float {a}
2:  .float {b}
"""
def cmp2(reg, n, n2=None):
    return GATE + f"""
    movne ip, #{n}
    moveq ip, #{2 * n if n2 is None else n2}
    cmp   {reg}, ip
    bx    lr
"""

VBL = lambda: f"""
    ldr   ip, ={VARS:#x}
    ldr   r3, [ip]
    add   r3, r3, #1
    str   r3, [ip]
    str   r0, [ip, #8]
    ldrb  r1, [r0, #0xc]
    cmp   r1, #2
    addlo r1, r1, #1
    strblo r1, [ip, #4]
    ldrb  r1, [ip, #4]
    cmp   r1, #0
    ldrbeq r1, [r0, #0xd]
    addeq r1, r1, #1
    strbeq r1, [ip, #4]
    mov   r3, #0
    cmp   r1, #2
    bne   3f
    ldr   r2, ={CRS_PTR:#x}
    ldr   r2, [r2]
    ldr   r1, ={MAGIC:#x}
    cmp   r2, #0
    beq   2f
1:  ldr   r2, [r2, #0x88]
    cmp   r2, #0
    beq   2f
    ldr   r3, [r2, #0x7c]
    cmp   r3, r1
    bne   1b
    mov   r3, #0
    strb  r3, [r0, #0xc]
    mov   r3, #1
    b     3f
2:  mov   r3, #0
    ldrb  r1, [ip, #5]
    cmp   r1, #0
    movne r1, #1
    strbne r1, [r0, #0xc]
3:  strb  r3, [ip, #5]
    b     0x00108a88
"""
PSTEP = GATE + """
    bne   1f
    vldr  s3, half
    vmul.f32 s1, s1, s3
1:  vadd.f32 s2, s0, s1
    bx    lr
"""
INPUT = f"""
    ldrb  r1, [r8, r0]
""" + GATE + """
    moveq r1, #1
    bx    lr
"""
TVEC = f"""
    mov   r7, r3
    ldr   ip, ={DSP:#x}
    ldrb  ip, [ip]
    cmp   ip, #0
    bxne  lr
""" + GATE + """
    lsleq r7, r7, #1
    bx    lr
"""
SUBS = GATE + ODD + """
    movsne r0, r0
    bxne  lr
    subs  r0, r0, #1
    bx    lr
"""

TAP = f"""
    ldr   ip, ={VARS + 12:#x}
    mov   r1, #3
    strb  r1, [ip]
    mov   r1, #0x17
    bx    lr
"""

F, B, S = "DllField", "DllBattle", "DllSequence"
HOOKS = {
    # --- engine (code.bin) ---
    "VBL": ("code", 0x0010682C, 0xEB000895, "bl", VBL),
    # 2D layout animations (r0 = the animation or 0, +0x10 its frame). One that does not loop takes its first step whole: the original
    # never draws frames 0 to 1, where a pane may not be placed yet (the opening circle after a door showed the whole scene for a picture).
    "LYT": ("code", 0x0014DF34, 0xED978A07, "bl", "    vldr  s16, [r7, #0x1c]\n" + GATE + """
    bxne  lr
    cmp   r0, #0
    bxeq  lr
    ldr   ip, [r0, #0x10]
    cmp   ip, #0
    bne   1f
    push  {r0, r1, r2, r3, ip, lr}
    bl    0x152598
    cmp   r0, #0
    pop   {r0, r1, r2, r3, ip, lr}
    bxeq  lr
1:  vldr  s17, half
    vmul.f32 s16, s16, s17
    bx    lr
"""),
    "SKY": ("code", 0x0045B77C, 0xED968A08, "bl", half("vldr s16, [r6, #0x20]", "s16", "s17")),
    "H3D": ("code", 0x00369F3C, 0xEDD01A0C, "bl", half("vldr s3, [r0, #0x30]", "s3", "s4")),
    "FADE": ("code", 0x0011C660, 0xE580300C, "b", """
    push  {ip}
""" + GATE + """
    pop   {ip}
    lsleq r3, r3, #1
    str   r3, [r0, #0xc]
    strb  ip, [r0, #0x45]
    strb  r4, [r0]
    pop   {r4, r5}
    bx    lr
"""),
    "PSTEP": ("code", 0x002ECD58, 0xEE301A20, "bl", PSTEP),
    "PSTEP2": ("code", 0x002ECDA4, 0xEE301A20, "bl", PSTEP),
    "INPUT1": ("code", 0x00357BCC, 0xE7D81000, "bl", INPUT),
    "INPUT2": ("code", 0x00357DDC, 0xE7D81000, "bl", INPUT),
    "TEXT1": ("code", 0x0038E674, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    "TEXT2": ("code", 0x0038E6EC, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    # state 4 of the message window (0x38F2F0) prints the next letters, two per update at the fast text speed:
    # odd updates answer 1 ("still printing") and print nothing. Field and battle.
    "PRINT": ("code", 0x0038F46C, 0xE1A00004, "bl", GATE + ODD + """
    moveq r0, r4
    bxeq  lr
    mov   r0, #1
    pop   {r4, r5, r6, r7, r8, pc}
"""),
    # MotionUpdate: frame += step. Field models (vtable xx31C in the page-aligned DllField) with < 64 curves
    # are props with a key on every frame: full step on even updates only (ORAS "STEP").
    "STEP": ("code", 0x00396670, 0xED901A09, "bl", """
    vldr  s2, [r0, #0x24]
""" + GATE + """
    bxne  lr
    ldrh  ip, [r0, #0x28]
    cmp   ip, #0x40
    bhs   2f
    ldr   ip, [r0]
    mov   ip, ip, lsl #20
    cmp   ip, #0x31c00000
    bne   2f
    ldr   ip, =0x660f00
    ldr   ip, [ip]
    tst   ip, #1
    bxeq  lr
    vsub.f32 s2, s2, s2
    bx    lr
2:  vldr  s3, half
    vmul.f32 s2, s2, s3
    bx    lr
"""),
    # --- field ---
    "DUR": (F, 0x79C58, 0xE1C421B0, "bl", dbl("strh ip, [r4, #0x10]", "r2")),
    "FTIME": (F, 0x73A10, 0xEDD50A1C, "bl", half("vldr s1, [r5, #0x70]", "s1", "s0")),
    "BLINK1": (F, 0x48214, 0xE2422001, "bl", every2("subeq r2, r2, #1")),
    "BLINK2": (F, 0x4826C, 0xE2422001, "bl", every2("subeq r2, r2, #1")),
    "WAIT1": (F, 0xDB1AC, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT2": (F, 0xDE91C, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT3": (F, 0xDEB18, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "WAIT4": (F, 0xDF6DC, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "TURN": (F, 0x79078, 0xE5C4601D, "bl", dbl("strb ip, [r4, #0x1d]", "r6", 255)),
    # Turning on the spot: the action chain takes 3 updates before the walk can start (tap = turn only). When
    # boosted the player's control (0xAF018, called at 0x20070) sleeps 3 more updates after a turn action (0x17).
    "TAP1": (F, 0x70970, 0xE3A01017, "bl", TAP),
    "TAPW": (F, 0x20070, 0xEB023BE8, "bl", GATE + f"""
    bne   1f
    ldr   ip, ={VARS + 12:#x}
    push  {{r0}}
    ldrb  r0, [ip]
    subs  r0, r0, #1
    strbpl r0, [ip]
    pop   {{r0}}
    bxpl  lr
1:  b     0xaf018
"""),
    "JUMP": (F, 0x79ABC, 0xE5C59003, "bl", dbl("strb ip, [r5, #3]", "r9", 127)),
}
# --- battle ---
# SQD: SeqSys Load doubles a sequence's length (+0x18) and every command's start/end in place, so
# the sequence steps every VBlank in half units (same record layout as Omega Ruby's).
SQD = GATE + """
    bne   9f
    ldr   r1, [r0, #0x18]
    lsl   r1, r1, #1
    str   r1, [r0, #0x18]
    ldr   r2, [r0, #0xc]
    add   r2, r2, #4
    ldr   r3, [r5, #4]
1:  ldr   r1, [r2]
    cmn   r1, #1
    beq   9f
    lsl   r1, r1, #1
    str   r1, [r2], #4
    ldr   r1, [r2]
    lsl   r1, r1, #1
    str   r1, [r2], #4
    ldr   r1, [r0, #0x20]
    cmp   r1, #2
    addge r2, r2, #2
    ldrh  r1, [r2, #2]
    add   r2, r2, #4
    cmp   r3, #0
    ldrne r1, [r3, r1, lsl #2]
    addne r2, r2, r1
    b     1b
9:  ldr   r1, [r0, #0xc]
    bx    lr
"""
# DSP = 1 while a sequence command runs: its durations are already doubled (TVEC leaves them)
SQDSP = f"""
    push  {{r4, lr}}
    ldr   ip, ={DSP:#x}
    ldrb  r4, [ip]
    mov   lr, #1
    strb  lr, [ip]
    blx   r3
    ldr   ip, ={DSP:#x}
    strb  r4, [ip]
    pop   {{r4, pc}}
"""
def cutb(target):                     # CUTF set while the battle camera samples its curves
    return f"""
    ldr   ip, ={CUTF:#x}
    str   lr, [ip, #4]
""" + GATE.replace("ip", "lr") + f"""
    moveq lr, #1
    movne lr, #0
    strb  lr, [ip]
    ldr   ip, ={target:#x}
    blx   ip
    ldr   ip, ={CUTF:#x}
    mov   r1, #0
    strb  r1, [ip]
    ldr   pc, [ip, #4]
"""
# CUT (entry of the curve sampler 0x491728: r0 curve, r1 out (1 or 3 floats), r2, r3 flags, s0 frame):
# at a fractional frame, look at n-1, n, n+1, n+2; when n..n+1 is a cut (or a hold beside a fast
# move, where the curve overshoots) sample n instead. Four 3-float buffers on the stack.
CUT = f"""
    ldr   ip, ={CUTF:#x}
    ldrb  ip, [ip]
    cmp   ip, #0
    beq   9f
    vcvt.s32.f32 s1, s0
    vcvt.f32.s32 s1, s1
    vcmp.f32 s1, s0
    vmrs  APSR_nzcv, fpscr
    beq   9f
    push  {{r4, r5, r6, r7, r8, lr}}
    vpush {{d8, d9}}
    sub   sp, sp, #56
    mov   r4, r0
    mov   r5, r1
    mov   r6, r2
    mov   r7, r3
    vmov.f32 s16, s0
    vmov.f32 s17, s1
    vldr  s18, 1f
    mov   r1, #0
    mov   r0, #48
4:  subs  r0, r0, #4
    str   r1, [sp, r0]
    bne   4b
    vsub.f32 s19, s1, s18
    mov   r8, sp
3:  mov   r0, r4
    mov   r1, r8
    mov   r2, r6
    add   r3, sp, #48
    vmov.f32 s0, s19
    bl    9f
    vadd.f32 s19, s19, s18
    add   r8, r8, #12
    add   r0, sp, #48
    cmp   r8, r0
    bne   3b
    mov   r0, sp
    bl    5f
    vmov.f32 s4, s1
    add   r0, sp, #24
    bl    5f
    vcmp.f32 s4, s1
    vmrs  APSR_nzcv, fpscr
    vmovlt.f32 s4, s1
    add   r0, sp, #12
    bl    5f
    vldr  s5, 2f
    vldr  s6, 6f
    vmul.f32 s2, s4, s5
    vadd.f32 s2, s2, s6
    vcmp.f32 s1, s2
    vmrs  APSR_nzcv, fpscr
    vmovgt.f32 s16, s17
    vmul.f32 s2, s1, s5
    vadd.f32 s2, s2, s6
    vcmp.f32 s2, s4
    vmrs  APSR_nzcv, fpscr
    vmovmi.f32 s16, s17
    vmov.f32 s0, s16
    mov   r0, r4
    mov   r1, r5
    mov   r2, r6
    mov   r3, r7
    bl    9f
    add   sp, sp, #56
    vpop  {{d8, d9}}
    pop   {{r4, r5, r6, r7, r8, pc}}
5:  vldr  s1, [r0]
    vldr  s2, [r0, #12]
    vsub.f32 s1, s1, s2
    vabs.f32 s1, s1
    vldr  s2, [r0, #4]
    vldr  s3, [r0, #16]
    vsub.f32 s2, s2, s3
    vabs.f32 s2, s2
    vadd.f32 s1, s1, s2
    vldr  s2, [r0, #8]
    vldr  s3, [r0, #20]
    vsub.f32 s2, s2, s3
    vabs.f32 s2, s2
    vadd.f32 s1, s1, s2
    bx    lr
9:  push  {{r4, r5, r6, r7, r8, lr}}
    b     0x0049172c
1:  .float 1.0
2:  .float 4.0
6:  .float 0.0001
"""
def imm2(op):                         # `op` (mov reg, #n) with reg doubled when boosted; flags kept
    r = op.split()[1].rstrip(",")
    return f"    push  {{r12}}\n    mrs   ip, CPSR\n    str   ip, [sp]\n" + GATE + f"""
    {op}
    lsleq {r}, {r}, #1
    pop   {{ip}}
    msr   CPSR_f, ip
    bx    lr
"""
def gated(call, skip):                # a per-update call: even updates only when boosted
    return GATE + ODD + f"    {call}\n    {skip}\n    bx    lr\n"

# The battle client runs on even updates only, but a press lasts one update when boosted (INPUT), so half of the presses on a message were
# lost. The odd update keeps the new presses of the key and touch devices (pointers at +0x14 and +0x1C of the client's globals, whose
# address is the literal at 0x6AD0); the even one adds them for the length of the client's call.
PADK, PADT = VARS + 0x40, VARS + 0x44
LCLI = GATE + f"""
    bxne  r1
    push  {{r0, r1, r4, r5, r6, r7, r8, lr}}
    ldr   ip, 9f
1:  sub   ip, pc, ip
    ldr   r6, [ip]
    ldr   r0, [r6, #0x14]
    bl    7f
    add   r4, r0, #4
    ldr   r0, [r6, #0x1c]
    bl    7f
    add   r5, r0, #9
    ldr   r6, [r4]
    ldrb  r7, [r5]
    ldr   r8, ={PADK:#x}
    ldr   ip, ={CNT:#x}
    ldr   ip, [ip]
    tst   ip, #1
    beq   2f
    str   r6, [r8]
    strb  r7, [r8, #4]
    mov   r0, #0
    b     3f
2:  ldr   r0, [r8]
    orr   r0, r0, r6
    str   r0, [r4]
    ldrb  r0, [r8, #4]
    orr   r0, r0, r7
    strb  r0, [r5]
    ldm   sp, {{r0, r1}}
    blx   r1
    str   r6, [r4]
    strb  r7, [r5]
3:  add   sp, sp, #8
    pop   {{r4, r5, r6, r7, r8, pc}}
7:  ldrb  r1, [r0, #0x1c]
    cmp   r1, #0
    ldreq r0, [r0, #0x34]
    bxeq  lr
    ldrb  r1, [r0, #0x1d]
    cmp   r1, #0
    ldreq r0, [r0, #0x44]
    ldrne r0, [r0, #0x30]
    bx    lr
9:  .word 1b + 8 - 0x6ad0
"""
B_, C_ = "DllBattle", "code"
BATTLE = {
    "SQD": (C_, 0x3AD3EC, 0xE590100C, "bl", SQD),
    "SQDSP": (C_, 0x3AD27C, 0xE12FFF33, "bl", SQDSP),
    "SQDSP2": (C_, 0x3AD104, 0xE12FFF33, "bl", SQDSP),
    "SQDSP3": (C_, 0x3ACE54, 0xE12FFF33, "bl", SQDSP),
    "C133A": (B_, 0x896C4, 0x11A00006, "bl", GATE + """
    lsleq r1, r1, #1
    mov   r0, r6
    cmp   r1, #0
    bx    lr
"""),
    "C133B": (B_, 0x896D4, 0xE5860018, "bl", GATE + """
    lsleq r0, r0, #1
    str   r0, [r6, #0x18]
    bx    lr
"""),
    # battle sound/scene object: a 60-update release timer (+0x2B0) and an update count (+0x3D0)
    "BTIM1": (C_, 0x447F54, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    "BTIM2": (C_, 0x447F6C, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    "CUT": (C_, 0x491728, 0xE92D41F0, "b", CUT),
    "CUTB1": (B_, 0xD50, 0, "word", cutb(0x49AD90)),
    "CUTB2": (B_, 0xD58, 0, "word", cutb(0x49AC2C)),
    "CAM": (B_, 0x3697C, 0xEE300A01, "bl", GATE + """
    bne   1f
    vldr  s3, half
    vmul.f32 s2, s2, s3
1:  vadd.f32 s0, s0, s2
    bx    lr
"""),
    "IDLE": (B_, 0x3B5E4, 0xE2800001, "bl", every2("addeq r0, r0, #1")),
    "MSGW": (B_, 0x2A444, 0xE2500001, "bl", SUBS),
    "BWAIT": (B_, 0x31F2C, 0xE2500001, "bl", SUBS),
    # HP bar: +0x48 steps to go, +0x4C hold. The moves' handlers (104, 105) set them on the doubled timeline and C104/C105
    # double their constants, so the bar runs on every update; the refresh of all the bars (outside sequences) gets its 40 and 5
    # doubled here. Skipping odd updates on top of that (Omega Ruby's GAUGE) made the wait after a hit 80 VBlanks longer.
    "HPALL": (B_, 0x72124, 0xE8850880, "bl", GATE + """
    mov   ip, #40
    lsleq ip, ip, #1
    str   ip, [r5]
    mov   ip, #5
    lsleq ip, ip, #1
    str   ip, [r5, #4]
    bx    lr
"""),
    "EXPA": (B_, 0x2BC94, 0xE2800002, "bl", GATE + """
    addne r0, r0, #2
    addeq r0, r0, #1
    bx    lr
"""),                                  # EXP bar: 2 per cent per update
    "EXPB": (B_, 0x2BCE0, 0xC2400001, "bl", GATE + ODD + """
    subeq r0, r0, #1
    msr   CPSR_f, #0
    bx    lr
"""),                                  # and its hold (runs on gt, and leaves gt)
    "MSGB": (B_, 0x2A36C, 0xE2800001, "bl", every2("addeq r0, r0, #1")),     # 25 updates in the message window
    # Commands 12 and 13 tell the attacker's motion when to start: frame of the hit (doubled) - the motion's own hit frame. The latter
    # is doubled here, and so are the 20 frames that command 12 adds. The result (+0x74C) is compared with the sequence's frame, or,
    # when negative, counted up to 0 before the sequence starts: one per update, so that count must not be gated (Omega Ruby's VDLY is).
    "HITA": (B_, 0x12BA8, 0x02866014, "bl", "    bxne  lr\n    add   r6, r6, #20\n" + GATE + """
    addeq r6, r6, #20
    cmp   r0, r0
    bx    lr
"""),
    "HITM": (B_, 0x12CC8, 0xE0460000, "bl", GATE + """
    subeq r0, r6, r0, lsl #1
    subne r0, r6, r0
    bx    lr
"""),
    "TVEC1": (B_, 0xCC9BC, 0xE1A07003, "bl", TVEC),
    "TVEC2": (B_, 0xCCC9C, 0xE1A07003, "bl", TVEC),
    "TVEC3": (B_, 0xCD038, 0xE1A07003, "bl", TVEC),
    "LSRV": (B_, 0x16080, 0xE12FFF32, "bl", gated("bxeq  r2", "mov   r0, #0")),
    "LSRV2": (B_, 0x160B0, 0xEB016331, "bl", gated("beq   0x6ed7c", "mov   r0, #0")),
    "LCLI": (B_, 0x160EC, 0xE12FFF31, "bl", LCLI),
    "THROW2": (B_, 0x7E190, 0x03A00028, "bl", GATE + """
    mov   r0, #40
    moveq r0, #81
    cmp   r0, r0
    bx    lr
"""),
    # the player's Pokemon comes out of the ball (task 0x7E36C and the throw before it): waits of 40, 5 and 10
    # updates, a scale that grows 0.1 per count, a rise of 30 updates and particles that live 40
    "THROW3": (B_, 0x7E1C0, 0xE3500028, "bl", cmp2("r0", 40, 81)),
    "APP1": (B_, 0x7E5B0, 0xE3500005, "bl", cmp2("r0", 5, 11)),
    "APP2": (B_, 0x7E6B0, 0xE350000A, "bl", cmp2("r0", 10, 20)),
    "APP3": (B_, 0x7E6D0, 0xEE209A29, "bl", half("vmul.f32 s18, s0, s19", "s18", "s0")),
    "APP4": (B_, 0x7EC98, 0xEBFED7AD, "bl", GATE + """
    lsleq r1, r1, #1
    b     0x34b54
"""),
    "APP5": (B_, 0x7EDE4, 0xE3A01028, "bl", GATE + """
    mov   r1, #40
    lsleq r1, r1, #1
    bx    lr
"""),
    # delay tasks (constants of 10, 18, 20 updates in their +8): count on even updates
    "DLY1": (B_, 0x76D68, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "DLY2": (B_, 0x788E0, 0xE2400001, "bl", every2("subeq r0, r0, #1")),
    "C104A": (B_, 0x7A598, 0x03A07028, "bl", imm2("mov r7, #40")),
    "C104B": (B_, 0x7A5A4, 0xE3A0B005, "bl", imm2("mov fp, #5")),
    "C105A": (B_, 0x8076C, 0x03A06028, "bl", imm2("mov r6, #40")),
    "C105B": (B_, 0x80778, 0xE3A0B005, "bl", imm2("mov fp, #5")),
}
HOOKS.update(BATTLE)
COND = {"EXPB", "THROW2", "C104A", "C105A", "C133A", "HITA"}
SHARE = {"MSGB": "IDLE", "BTIM2": "BTIM1", "SQDSP2": "SQDSP", "SQDSP3": "SQDSP", "TVEC2": "TVEC1", "TVEC3": "TVEC1", "BWAIT": "MSGW", "DLY2": "DLY1", "PSTEP2": "PSTEP", "INPUT2": "INPUT1", "TEXT2": "TEXT1", "BLINK2": "BLINK1", "WAIT2": "WAIT1", "WAIT3": "WAIT1", "WAIT4": "WAIT1"}
OFF = set(x for x in os.environ.get("OFF", "").split(",") if x)       # bench: leave these hooks out

@functools.lru_cache(None)
def assemble(addr, src):
    with tempfile.TemporaryDirectory() as d:
        s, o, e, b = (os.path.join(d, n) for n in ("p.s", "p.o", "p.elf", "p.bin"))
        tail = "\n    .balign 4\nhalf: .float 0.5\n" if re.search(r"\bhalf\b", src) else ""
        open(s, "w").write(".syntax unified\n.arm\n.global _start\n_start:\n" + src + tail + "\n    .pool\n")
        for c in ([PRE + "as", "-mcpu=mpcore", "-mfpu=vfpv2", "-mfloat-abi=hard", "-o", o, s],
                  [PRE + "ld", "-Ttext=0x%08X" % addr, "-e", "_start", "-o", e, o],
                  [PRE + "objcopy", "-O", "binary", "-j", ".text", e, b]):
            r = subprocess.run(c, capture_output=True, text=True)
            if r.returncode: raise SystemExit(src + r.stderr)
        data = open(b, "rb").read()
    return struct.unpack(f"<{len(data) // 4}I", data)

def br(op, a, t): return op | ((t - a - 8) >> 2) & 0xFFFFFF

def layout(info=None):
    out, at, placed = {}, {m: [list(g) for g in GAP[m]] for m in GAP}, {}
    for n, (m, a, orig, how, src) in HOOKS.items():
        if n in OFF: continue
        if SHARE.get(n) in placed: cave = placed[SHARE[n]]
        else:
            src = src() if callable(src) else src
            for g in at[m]:
                w = assemble(g[0], src)
                if g[0] + 4 * len(w) <= g[1]: break
            else: raise SystemExit(f"no cave space in {m} for {n}")
            cave = g[0]; g[0] += 4 * len(w)
            out.setdefault(m, {}).update({cave + 4 * i: x for i, x in enumerate(w)})
        placed[n] = cave
        if how == "word": a -= 4; orig = 0xE51FF004
        cond = orig & 0xF0000000 if how == "bl" and (orig >> 28) != 14 and n in COND else 0xE0000000
        out.setdefault(m, {})[a] = br((0x0B000000 if how == "bl" else 0x0A000000) | cond, a, cave)
    for m in out:
        if m != "code": out[m][0x7C] = MAGIC
    if info is not None: info.update({m: [hex(g[1] - g[0]) for g in v] for m, v in at.items()})
    return out

def check():
    """Every hook site still holds its original word in the player's files."""
    sys.path.insert(0, HERE)
    from armdis import load
    for n, (m, a, orig, how, src) in HOOKS.items():
        w, b = load(m); x = int(w[((a - 4 if how == "word" else a) - b) // 4])
        assert x == (0xE51FF004 if how == "word" else orig), (n, hex(x))

def cros(emu):
    """{name: base} of the loaded CROs."""
    r, p = {}, emu.read(CRS_PTR)
    while p:
        p = emu.read(p + 0x88)
        if p:
            q = emu.read(p + 0x84); r[emu.read_bytes(q, 40).split(b"\0")[0].decode("latin1")] = p
    return r

def stale(emu, m, base, ws):
    """A state saved with an older patch still branches to its caves: put back the original word of hooks that no longer exist."""
    import numpy as np
    sys.path.insert(0, HERE); from armdis import load
    w, o = load(m); lo, hi = o, GAP[m][0][0]; r = np.frombuffer(emu.read_bytes(base + lo, hi - lo), "<u4")
    off = ((r & 0xFFFFFF).astype(np.int64) ^ 0x800000) - 0x800000; t = np.arange(len(r)) * 4 + lo + 8 + off * 4
    hit = ((r >> 25) & 7 == 5) & np.logical_or.reduce([(t >= g[0]) & (t < g[1]) for g in GAP[m]])
    for i in np.nonzero(hit)[0]:
        a = int(i) * 4 + lo
        if a not in ws and int(w[i]) != int(r[i]): emu.write(base + a, int(w[i]), 4); print("stale hook taken out", m, hex(a))

def apply(emu, mods=None):
    """Write the patch right after load_state (before the JIT compiles the hooked code)."""
    L = layout(); base = cros(emu); done = []
    for m, ws in L.items():
        if m == "code": b = 0
        elif m in base: b = base[m]
        else: continue
        stale(emu, m, b, ws)
        for a, w in ws.items(): emu.write(a + b, w, 4)
        done.append(m)
    return done

if __name__ == "__main__":
    i = {}; check(); L = layout(i); print({m: len(v) for m, v in L.items()}, "free:", i)
