@ Pokemon Platinum (US), 120 fps (F = 4 only): per-step clocks of the map objects, the camera and the field
@ effects that the 60 fps codes do not cover (or cover without looking at the flag).
@ Built at 0x023DF800 by notes/build_codes.py (F, SH = log2(F)). FLAG 0x023DF0F0 = 1: the step is one of F,
@ STEP 0x023DF0F3 (gate120.s). Two ways of keeping the original speed:
@  - motion: distance / F for F times as many steps,
@  - waits (whole counters): keep the original numbers and count only when STEP % F = 0. Nothing to round,
@    and a wait that crosses a change of rate (a dialogue starts) stays right.
@ Fixed entry table: the patched sites jump here.
    b     walk                  @ 800
    b     delay                 @ 804
    b     npcwait               @ 808
    b     npcspin               @ 80C
    b     jump                  @ 810
    b     jumph                 @ 814
    b     jumpy                 @ 818
    b     uninit                @ 81C
    b     unstep                @ 820
    b     fxwait                @ 824
    b     mataw                 @ 828
    b     camera                @ 82C

@ count: Z set = count on this step (30 fps step, or STEP % F = 0). Uses r12 only.
count:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    bxeq  lr
    ldr   r12, litFlag
    ldrb  r12, [r12, #3]
    tst   r12, #F-1
    bx    lr

@ Walks of every map object, update 0x020659C8, site 0x020659D2 (was ldr r1,[r4,#4] + ldr r2,[r4,#8]). Data r4:
@ +2 steps left, +4 direction, +8 distance per step (fx32). The walk starts with the original numbers and is
@ cut in F here (distances are multiples of 0x800: exact). The upper half of the direction, always 0, marks
@ the walks already cut: one that goes on at 30 (a dialogue waits for it) does F of its steps at once.
walk:
    ldrh  r1, [r4, #4]
    ldr   r2, [r4, #8]
    ldrh  r3, [r4, #6]          @ 1: cut
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, r3
    ldrh  r0, [r4, #2]
    bne   1f
    bx    lr
1:  cmp   r12, #0
    beq   2f
    mov   r2, r2, asr #SH       @ 30 -> 120
    str   r2, [r4, #8]
    mov   r0, r0, lsl #SH
    strh  r0, [r4, #2]
    strh  r12, [r4, #6]
    bx    lr
2:  cmp   r0, #F                @ a cut walk at 30: min(F, steps left) steps
    movgt r0, #F
    mul   r2, r0, r2
    ldrh  r3, [r4, #2]
    sub   r3, r3, r0
    add   r3, r3, #1            @ (the original takes the last one off)
    strh  r3, [r4, #2]
    bx    lr

@ Movement action Delay, update 0x020662C4, site 0x020662D2 (was subs r1,r1,#1 + str r1,[r0]).
delay:
    mov   r3, lr
    bl    count
    subeq r1, r1, #1
    str   r1, [r0]
    bx    r3

@ Wandering (0x02064704) and looking around (0x020645F2) NPCs: steps until the next move, 16 to 64
@ (was subs r1,r1,#1 + strh r1,[r4,#2]).
npcwait:
    mov   r3, lr
    bl    count
    subeq r1, r1, #1
    strh  r1, [r4, #2]
    bx    r3
@ NPCs that turn round and round, 24 steps each way: site 0x02064A42 (was adds r0,r0,#1 + str r0,[r4,#4]).
npcspin:
    mov   r3, lr
    bl    count
    addeq r0, r0, #1
    str   r0, [r4, #4]
    bx    r3

@ MovementAction_InitJump 0x02065E0C (ledges, hops): r6 distance per step, r7 steps.
@ Site 0x02065E1C (was strb r4,[r0,#0xc] + str r6,[r0]).
jump:
    strb  r4, [r0, #0xC]
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r6, r6, asr #SH
    movne r7, r7, lsl #SH
    str   r6, [r0]
    bx    lr
@ Its height clock (index into a 16-entry table, 8.8 fixed point, advance per step at data +8).
@ Site 0x02065E30 (was ldrh r1,[r2,#0x18] + strh r1,[r0,#8]) sits between a cmp and its bne: keep the flags.
jumph:
    mrs   r3, cpsr
    ldrh  r1, [r2, #0x18]
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, lsr #SH
    strh  r1, [r0, #8]
    strb  r12, [r0, #0xE]       @ started at 120 (cross120.s)
    msr   cpsr_f, r3
    bx    lr
@ Height itself, site 0x02065F18 (was lsrs r0,r0,#0xe + ldr r0,[r2,r0], r2 table, r0 = index << 16, r4 data,
@ clock at +0xA): between two entries at 120, interpolated, or the height would still move 30 times a second.
jumpy:
    mov   r0, r0, lsr #14
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    ldreq r0, [r2, r0]
    bxeq  lr
    add   r12, r0, #4
    cmp   r12, #60
    movgt r12, #60
    ldr   r12, [r2, r12]
    ldr   r0, [r2, r0]
    sub   r12, r12, r0
    ldrb  r3, [r4, #0xA]        @ fraction of the clock
    mul   r3, r12, r3
    add   r0, r0, r3, asr #8
    bx    lr

@ Walks with a table of uneven distances (bicycle): init 0x02066520, site 0x02066534 (was strh r7,[r0,#4] +
@ adds r0,r5,#0, r7 = steps). The rate at the start is kept in the data's +2 (written there, never read by
@ the game), so a walk that crosses a change of rate still covers its tile.
uninit:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r12, #SH
    strh  r12, [r0, #2]
    mov   r3, r7, lsl r12
    strh  r3, [r0, #4]
    mov   r0, r5
    bx    lr
@ update 0x02066560, site 0x02066574 (was lsls r2,r2,#2 + ldr r2,[r6,r2], r2 = step, r6 = table)
unstep:
    ldrh  r3, [r4, #2]
    mov   r2, r2, asr r3
    ldr   r2, [r6, r2, lsl #2]
    mov   r2, r2, asr r3
    bx    lr

@ Field effect with a wait of 30 steps over a character, ov5 0x021F51F0 (was adds r0,r0,#1 + str r0,[r4,#4]).
fxwait:
    mov   r3, lr
    bl    count
    addeq r0, r0, #1
    str   r0, [r4, #4]
    bx    r3
@ Blinking exit arrow, 16 steps each way, ov5 0x021F634A (was adds r0,r0,#1 + str r0,[r5,#0x1c]).
mataw:
    mov   r3, lr
    bl    count
    addeq r0, r0, #1
    str   r0, [r5, #0x1C]
    bx    r3

@ Camera follow 0x02020250 (r0 camera, r1 target's movement in this step, r2 out: the camera's movement): x and
@ z at once, y through a ring of the last 6 steps' movements (camera +0x64). Run once per original step, with
@ the y of F steps added up, and give its output out in F parts (the last takes the remainder): the same delay,
@ and no height is ever lost. At 30 the leftovers are added to the first step.
@ Entry hook (ldr r3,[pc,#0] + bx r3 + literal). VARS (not written by the codes): PEND y in, REM y still to
@ give out, LEFT parts, then two vectors.
camera:
    ldr   r3, [r0, #0x64]
    cmp   r3, #0
    beq   camorig
    stmfd sp!, {r4, r5, r6, r7, r8, lr}
    mov   r4, r0
    mov   r5, r1
    mov   r6, r2
    ldr   r7, litVars
    ldr   r8, [r7]              @ PEND
    ldr   r3, [r5, #4]
    add   r8, r8, r3
    str   r8, [r7]
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    beq   camslow
    bl    count
    bne   1f
    bl    camring               @ r0 = the ring's y for this original step
    ldr   r1, [r7, #4]
    add   r0, r0, r1
    str   r0, [r7, #4]          @ REM
    mov   r1, #F
    str   r1, [r7, #8]          @ LEFT
1:  ldr   r0, [r7, #4]
    ldr   r1, [r7, #8]
    mov   r2, r0
    cmp   r1, #4
    moveq r2, r0, asr #2
    cmp   r1, #3
    ldreq r2, [r7, #0xC]
    cmp   r1, #2
    ldreq r2, [r7, #0xC]
    str   r2, [r7, #0xC]        @ PART (a quarter, the last step takes what is left)
    sub   r0, r0, r2
    str   r0, [r7, #4]
    cmp   r1, #0
    subgt r1, r1, #1
    str   r1, [r7, #8]
    b     camout
camslow:
    bl    camring
    ldr   r2, [r7, #4]
    add   r2, r2, r0
    mov   r1, #0
    str   r1, [r7, #4]
    str   r1, [r7, #8]
camout:
    ldr   r0, [r5]
    ldr   r1, [r5, #8]
    str   r0, [r6]
    str   r2, [r6, #4]
    str   r1, [r6, #8]
    ldmfd sp!, {r4, r5, r6, r7, r8, pc}
@ camring: the original with (0, PEND, 0) -> r0 = its y, PEND = 0
camring:
    stmfd sp!, {r3, lr}
    mov   r0, #0
    ldr   r1, [r7]
    str   r0, [r7]
    str   r0, [r7, #0x10]
    str   r1, [r7, #0x14]
    str   r0, [r7, #0x18]
    mov   r0, r4
    add   r1, r7, #0x10
    add   r2, r7, #0x1C
    bl    camorig
    ldr   r0, [r7, #0x20]
    ldmfd sp!, {r3, pc}
@ the 4 replaced instructions: push {r3-r7,lr}, adds r5,r0,#0, ldr r7,[r5,#0x64], adds r4,r1,#0
camorig:
    stmfd sp!, {r3, r4, r5, r6, r7, lr}
    mov   r5, r0
    ldr   r7, [r5, #0x64]
    mov   r4, r1
    ldr   r12, litCam
    bx    r12

litFlag: .word 0x023DF0F0
litVars: .word 0x023DFB00
litCam:  .word 0x02020259
