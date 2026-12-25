@ Spider-Man: Shattered Dimensions (USA): the game itself takes 120 steps a second in play.
@ An original step is split in 4 passes of the main loop (oG = 0..3), one refresh each. In every pass each character has
@ its whole update: input, speed, animation, movement, collisions, hits and changes of state, with a quarter of the
@ movement and of the animation. What the original counts in steps (time in a state, age of a button, AI, HUD, scripts)
@ advances in one pass of 4. Speeds keep the original's units (per step), so no threshold of the game changes.
@ Each character has its own clock (phase 0..3 in a slot): it starts again when its state changes.
    .equ SLOTS, 0x01FFCC00      @ (free ITCM) 24 of 32 bytes: actor, phase, V0 x y (speed at the start of the step), V1 x y (new), stamp
    .equ NSLOT, 24
    .equ oLIVE, 0xB8            @ 1: this pass is a quarter of a step
    .equ oG,    0xBC            @ which quarter
    .equ oQ,    0xC0            @ slot of the character being updated, or 0
    .equ oHOLD, 0xC4            @ 1: not the last quarter of its step: counters wait
    .equ oTICK, 0xC8            @ refreshes since the start
    .equ oLAST, 0xCC            @ refresh in which the last pass ended
    .equ oINST, 0xD0            @ 1: hooks in ITCM placed
    .equ oACC,  0xD4            @ buttons pressed, released since the last whole step (2 halfwords)
    .equ oHPREV,0xD8            @ buttons held in the last whole step
    .equ oVIEW, 0xDC            @ 1: the 30 Hz view of the input is on
    .equ oTPREV,0xE0            @ touch in the last whole step (8 bytes)
    .equ oSAVE, 0xE8            @ the real values meanwhile (4 + 4 + 8 bytes)
    .equ oHERO, 0xF8            @ 1: the character being updated is Spider-Man
    .equ oCUT,  0xFC            @ 1: a button ends the step of the hero now
    .equ PAD,   0x0215E004      @ +2 held, +4 before, +6 pressed, +8 released
    .equ TOUCH, 0x0215E044      @ 8 bytes now, 8 bytes before
    .equ VTHERO,0x021310DC

@ quarter p of v: the four add up to v exactly. Uses r4
    .macro quart v, p
    mul   r4, \v, \p
    add   \v, r4, \v
    mov   \v, \v, asr #2
    sub   \v, \v, r4, asr #2
    .endm

@ ---- a bullet (r4 = process, r7 = object, r5 = ST; the registers of gate are on the stack): a quarter of its speed
@ (+0x10, +0x14) in every pass. Its picture and its life count in the first one, the way and the hits in all.
bullet:
    ldr   r2, [r4, #0xC]
    ldr   r3, [r5, #oG]
    cmp   r2, #3                @ running; if not, as the others
    cmpne r3, #0
    popne {r4, r5, r6, r7, r8, pc}
    mov   r6, r4
    ldr   r0, [r7, #0x10]
    ldr   r1, [r7, #0x14]
    push  {r0, r1}
    quart r0, r3
    quart r1, r3
    push  {r0, r1}
    str   r0, [r7, #0x10]
    str   r1, [r7, #0x14]
    cmp   r3, #0
    mov   r0, r6
    ldreq r1, =0x01FFA5B5
    movne r0, r7
    ldrne r1, =fly
    bl    call
    pop   {r0, r1, r2, r3}
    ldr   r6, [r7]
    ldr   r4, =0x0212B984       @ still there?
    cmp   r6, r4
    popne {r4, r5, r6, r7, r8, pc}
    ldr   r6, [r7, #0x10]
    cmp   r6, r0
    movne r2, r6, lsl #2        @ sent back by somebody
    str   r2, [r7, #0x10]
    ldr   r6, [r7, #0x14]
    cmp   r6, r1
    movne r3, r6, lsl #2
    str   r3, [r7, #0x14]
    pop   {r4, r5, r6, r7, r8, pc}
fly:
    push  {r4, lr}
    sub   sp, sp, #0x10
    mov   r4, r0
    ldr   pc, =0x020408A5       @ the rest of the game's own update: way, hits, end

@ ---- vtable of Map: its update
mapstep:
    ldr   r12, =ST
    ldr   r1, [r12, #oINST]
    ldr   r2, [r12, #oMODE]
    ldr   r3, =LATE             @ a demo of the abilities menu: buttons recorded one a step, so whole steps drawn at 120
    ldr   r3, [r3, #12]
    cmp   r3, #0
    movne r1, #0
    ldrb  r3, [r0, #8]          @ first step of a map: it makes Spider-Man and the rest, and has to be whole, whatever the
    cmp   r3, #0                @ quarter (the demos of the abilities menu run it by themselves and use Spider-Man at once)
    streq r3, [r12, #oG]
    streq r3, [r12, #oLIVE]
    moveq r1, #0
    ldr   r3, =0x02133904       @ how much two bodies push each other apart in a step, at most
    ands  r1, r1, r2
    ldreq r2, =0x547
    ldrne r2, =0x152
    str   r2, [r3]
    ldreq pc, =0x020D0B59
    str   r1, [r12, #oLIVE]
    ldr   r1, [r12, #oG]
    cmp   r1, #0
    push  {r4, lr}
    bne   1f
    mov   r4, r0                @ the whole of it, with the buttons of the step (START and SELECT are looked at in its end)
    bl    viewon
    mov   r0, r4
    ldr   r1, =0x020D0B59
    bl    call
    pop   {r4, lr}
    b     viewoff
1:  ldr   r4, [r0, #0xC]
    add   r0, r4, #0x130        @ calls waiting
    ldr   r1, =0x020AC769
    bl    call
    ldr   r0, =0x02162D10       @ actors
    ldr   r0, [r0]
    ldr   r1, =0x01FFA749
    bl    call
    ldr   r0, =0x02162E7C       @ and a second list
    ldr   r0, [r0]
    ldr   r1, =0x01FFA749
    bl    call
    ldr   r0, =0x02162E38       @ camera
    ldr   r0, [r0]
    ldr   r1, =0x020C6031
    bl    call
    add   r0, r4, #0x144
    ldr   r1, =0x020AC769
    bl    call
    pop   {r4, pc}

@ ---- 020DCBFC, 020DC708, were bl 01FFA5B4: the demo runs its map
demo:
    push  {r4, lr}
    ldr   r4, =LATE
    mov   r1, #1
    str   r1, [r4, #12]
    ldr   r1, =0x01FFA5B5
    bl    call
    mov   r1, #0
    str   r1, [r4, #12]
    pop   {r4, pc}

@ ---- one process of a list (01FFA766, was bl 01FFA5B4)
gate:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    cmp   r1, #0
    ldreq pc, =0x01FFA5B5
    push  {r4, r5, r6, r7, r8, lr}
    mov   r4, r0
    mov   r5, r12
    ldr   r7, [r4, #4]
    cmp   r7, #0
    beq   1f
    sub   r7, r7, #4
    ldr   r8, [r7]
    ldr   r1, [r8, #8]
    ldr   r2, =0x020A92A1
    cmp   r1, r2
    beq   2f
    ldr   r2, =0x0204088D
    cmp   r1, r2
    beq   bullet
    ldr   r1, [r5, #oG]
    cmp   r1, #0
    popne {r4, r5, r6, r7, r8, pc}
1:  ldr   r8, [r5, #oVIEW]
    bl    viewon
    mov   r0, r4
    ldr   r1, =0x01FFA5B5
    bl    call
    cmp   r8, #0
    bleq  viewoff
    pop   {r4, r5, r6, r7, r8, pc}
2:  ldr   r0, [r5, #oVIEW]      @ a character looks at the buttons of this very moment
    push  {r0, r1}
    bl    viewoff
    mov   r0, r7
    mov   r1, #1
    bl    slot
    mov   r6, r0
    ldr   r0, [r6, #4]
    cmp   r0, #0
    beq   3f
    ldr   r1, [r7, #0x18]       @ somebody gave it another speed (a jump): the step goes on from that one
    ldr   r2, [r6, #16]
    cmp   r1, r2
    strne r1, [r6, #8]
    ldr   r1, [r7, #0x1C]
    ldr   r2, [r6, #20]
    cmp   r1, r2
    strne r1, [r6, #12]
3:  cmp   r0, #3
    movne r0, #1
    moveq r0, #0
    str   r0, [r5, #oHOLD]
    str   r6, [r5, #oQ]
    ldr   r1, =VTHERO
    cmp   r8, r1
    moveq r0, #1
    movne r0, #0
    str   r0, [r5, #oHERO]
    mov   r0, r4
    ldr   r1, =0x01FFA5B5
    bl    call
    ldr   r3, [r6, #4]
    ldr   r0, [r5, #oCUT]
    cmp   r0, #0
    beq   4f
    add   r3, r3, #1
    mov   r2, r6
    mov   r1, r7
    bl    part
    mov   r3, #3
4:  add   r3, r3, #1
    and   r3, r3, #3
    str   r3, [r6, #4]
    mov   r0, #0
    str   r0, [r5, #oCUT]
    str   r0, [r5, #oQ]
    str   r0, [r5, #oHOLD]
    pop   {r0, r1}
    cmp   r0, #0
    blne  viewon
    pop   {r4, r5, r6, r7, r8, pc}

@ slot of actor r0 (r1 = 1: make it if there is none, in place of the one unused for longest); returns it or 0
slot:
    push  {r4, r5, r6, r7, lr}
    ldr   r2, =SLOTS
    mov   r3, #NSLOT
    ldr   r12, =ST
    ldr   r12, [r12, #oTICK]
    mov   r5, r2                @ oldest and its age
    mov   r6, #0
1:  ldr   r4, [r2]
    cmp   r4, r0
    beq   3f
    ldr   r7, [r2, #24]
    sub   r7, r12, r7
    cmp   r7, r6
    movhi r6, r7
    movhi r5, r2
    add   r2, r2, #32
    subs  r3, r3, #1
    bne   1b
    cmp   r1, #0
    moveq r0, #0
    beq   4f
    mov   r2, r5
    str   r0, [r2]
    mov   r4, #0
    str   r4, [r2, #4]
3:  mov   r0, r2
    cmp   r1, #0
    strne r12, [r2, #24]
4:  pop   {r4, r5, r6, r7, pc}

@ a step ends after r3 quarters: the speed has changed that part of the way (r1 = actor, r2 = slot)
part:
    push  {r4, r5, r6, r7, lr}
    add   r1, r1, #0x18
    add   r2, r2, #8
    mov   r7, #2
1:  ldr   r4, [r1]
    ldr   r5, [r2, #8]          @ V1
    cmp   r4, r5
    bne   2f
    ldr   r6, [r2]              @ V0
    sub   r5, r5, r6
    mul   r4, r5, r3
    add   r4, r6, r4, asr #2
    str   r4, [r1]
    str   r4, [r2, #8]
2:  add   r1, r1, #4
    add   r2, r2, #4
    subs  r7, r7, #1
    bne   1b
    pop   {r4, r5, r6, r7, pc}

@ ---- 30 Hz view of the input, for what still runs once a step: presses of the 4 passes, and what was held a step ago
viewon:
    ldr   r12, =ST
    ldr   r0, [r12, #oVIEW]
    cmp   r0, #0
    bxne  lr
    ldr   r0, [r12, #oLIVE]
    cmp   r0, #0
    bxeq  lr
    str   r0, [r12, #oVIEW]
    ldr   r3, =PAD
    ldrh  r0, [r3, #4]
    strh  r0, [r12, #oSAVE]
    ldrh  r0, [r12, #oHPREV]
    strh  r0, [r3, #4]
    ldrh  r0, [r3, #6]
    ldrh  r1, [r3, #8]
    strh  r0, [r12, #oSAVE + 2]
    strh  r1, [r12, #oSAVE + 4]
    ldrh  r0, [r12, #oACC]
    ldrh  r1, [r12, #oACC + 2]
    strh  r0, [r3, #6]
    strh  r1, [r3, #8]
    ldr   r3, =TOUCH
    ldr   r0, [r3, #8]
    ldr   r1, [r3, #12]
    str   r0, [r12, #oSAVE + 8]
    str   r1, [r12, #oSAVE + 12]
    ldr   r0, [r12, #oTPREV]
    ldr   r1, [r12, #oTPREV + 4]
    str   r0, [r3, #8]
    str   r1, [r3, #12]
    bx    lr
viewoff:
    ldr   r12, =ST
    ldr   r0, [r12, #oVIEW]
    cmp   r0, #0
    bxeq  lr
    mov   r0, #0
    str   r0, [r12, #oVIEW]
    ldr   r3, =PAD
    ldrh  r0, [r12, #oSAVE]
    strh  r0, [r3, #4]
    ldrh  r0, [r12, #oSAVE + 2]
    ldrh  r1, [r12, #oSAVE + 4]
    strh  r0, [r3, #6]
    strh  r1, [r3, #8]
    ldr   r3, =TOUCH
    ldr   r0, [r12, #oSAVE + 8]
    ldr   r1, [r12, #oSAVE + 12]
    str   r0, [r3, #8]
    str   r1, [r3, #12]
    bx    lr
    .ltorg

@ ======== inside the update of a character (hooks in ITCM; r5 = its data, [r5] = actor)
@ ---- 01FFA834, was blx 020A9034: the AI thinks once a step, the player's buttons are read every time
ctrl:
    ldr   r12, =ST
    ldr   r1, [r12, #oQ]
    cmp   r1, #0
    beq   1f
    ldr   r2, [r12, #oHERO]
    ldr   r1, [r1, #4]
    cmp   r2, #0
    bne   2f
    cmp   r1, #0
    bxne  lr
1:  ldr   pc, =0x020A9035
2:  cmp   r1, #3
    beq   1b
    push  {r4, r5, r6, lr}      @ a button while moving: its step ends here, so it answers in this same pass
    ldr   r4, [r5, #0x13C]
    ldr   r6, [r4, #4]          @ buttons waiting
    ldr   r1, =0x020A9035
    blx   r1
    ldr   r0, [r4, #4]
    cmp   r0, r6
    ble   4f
    ldr   r0, [r4, #0xF4]
    ldr   r0, [r0]
    adr   r1, moving
3:  ldr   r2, [r1], #4
    cmp   r2, #0
    beq   4f
    cmp   r2, r0
    bne   3b
    ldr   r12, =ST
    mov   r0, #1
    str   r0, [r12, #oCUT]
    mov   r0, #0
    str   r0, [r12, #oHOLD]
4:  pop   {r4, r5, r6, pc}
moving:
    .word 0x0212dfb8, 0x0212f710, 0x0212fc38, 0x0212fe14, 0x0212f5a8, 0x0212e988, 0x0212dddc, 0x0212f050  @ HeroBasicMotion, WallCrawl, WebSwing, WebZip, WallActions, Hover, Glide, StupidCrawl
    .word 0

@ ---- 01FFAA44, was blx r2: new speed from the one at the start of the step. A wall touched in any quarter of a step (+0x208, its
@ sign = the side) halves the speed in the whole of the next one, as in the original: flags +0x270, bits 26 and 27 (free) =
@ touched in this step, in the last one; 31 = the side
vel:
    ldr   r12, =ST
    ldr   r3, [r12, #oQ]
    cmp   r3, #0
    bxeq  r2
    push  {r4, r6, r7, lr}
    mov   r4, r0
    mov   r6, r3
    ldr   r7, [r5]
    ldr   r12, [r6, #4]
    cmp   r12, #0
    ldreq r0, [r7, #0x18]
    ldreq r3, [r7, #0x1C]
    streq r0, [r6, #8]
    streq r3, [r6, #12]
    ldrne r0, [r6, #8]
    ldrne r3, [r6, #12]
    strne r0, [r7, #0x18]
    strne r3, [r7, #0x1C]
    ldr   r1, [r5, #0x270]
    ldr   r3, [r5, #0x208]
    cmp   r3, #0
    orrne r1, r1, #0x04000000
    bicne r1, r1, #0x80000000
    orrmi r1, r1, #0x80000000
    cmp   r12, #0
    biceq r1, r1, #0x08000000
    andeq r12, r1, #0x04000000
    orreq r1, r1, r12, lsl #1
    biceq r1, r1, #0x04000000
    str   r1, [r5, #0x270]
    push  {r3, lr}
    tst   r1, #0x08000000
    moveq r3, #0
    movne r3, #0x1000
    tstne r1, #0x80000000
    rsbne r3, r3, #0
    str   r3, [r5, #0x208]
    mov   r0, r4
    ldr   r1, [r5, #0x13C]      @ as the game had it: the state
    ldr   r1, [r1, #0xF4]
    blx   r2
    pop   {r3, lr}
    str   r3, [r5, #0x208]
    ldr   r0, [r4]
    ldr   r1, [r4, #4]
    str   r0, [r6, #16]
    str   r1, [r6, #20]
    pop   {r4, r6, r7, pc}

@ ---- 01FFAACC, was blx 02014264 (r0 = animation, r1 = 1): a quarter of its speed ([r0+0x690]).
@ The end (or the turn of a loop) is left for the last quarter: the game looks once a step whether it ended, so it has to
@ happen in the pass in which it looks, and in the same step as in the original. Slot + 28: what it moved in this step
anim:
    ldr   r12, =ST
    ldr   r2, [r12, #oQ]
    cmp   r2, #0
    ldreq pc, =0x02014265
    push  {r4, r5, r6, r7, r8, lr}
    mov   r7, r2
    mov   r5, r0
    ldr   r6, [r5, #0x690]
    ldr   r3, [r7, #4]
    ldr   r8, [r7, #28]
    cmp   r3, #0
    moveq r8, #0
    cmp   r3, #3
    subeq r8, r6, r8            @ last quarter: whatever is missing
    beq   2f
    mov   r8, r6
    quart r8, r3
    add   r4, r5, #0x1AC
    add   r1, r4, #0x400
    ldrb  r1, [r1, #0xC2]
    mov   r2, #0x25C
    mul   r0, r1, r2
    add   r4, r4, r0
    add   r4, r4, #4            @ the animation in use: +4 = address of its frame, +8 = it loops
    ldr   r1, [r4, #4]
    cmp   r1, #0
    beq   1f
    ldr   r1, [r4]
    ldr   r1, [r1, #0x1C]       @ how many frames
    mov   r0, r4
    blx   r1
    ldrb  r1, [r4, #8]
    cmp   r1, #0
    subeq r0, r0, #1
    ldr   r1, [r4, #4]
    ldr   r1, [r1]
    add   r1, r1, r8
    cmp   r1, r0, lsl #12
    movge r8, #0
1:  ldr   r3, [r7, #4]
    ldr   r0, [r7, #28]
    cmp   r3, #0
    moveq r0, #0
    add   r0, r0, r8
    str   r0, [r7, #28]
2:  str   r8, [r5, #0x690]
    mov   r0, r5
    mov   r1, #1
    ldr   r2, =0x02014265
    blx   r2
    str   r6, [r5, #0x690]
    pop   {r4, r5, r6, r7, r8, pc}

@ ---- 01FFA978, was blx 020135E0 (has the animation ended?) and 01FFA9D4, was ldr r0, [r1, #0xC] (turns of its loop):
@ only in the pass in which the states look
ended:
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    cmp   r12, #0
    ldreq pc, =0x020135E1
    mov   r0, #0
    bx    lr
looped:
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    ldr   r0, [r1, #0xC]
    cmp   r12, #0
    movne r0, #0
    bx    lr

@ ---- 0201428A: time of the blend between two animations, a quarter too
blend:
    add   r0, r0, r3
    ldr   r2, =ST
    ldr   r2, [r2, #oQ]
    cmp   r2, #0
    moveq r2, #0x1000
    movne r2, #0x400
    bx    lr

@ ---- 01FFAD44, was ldr r3,[r0,#0x1c]; ldr r2,[r0,#0x18]: the part of the speed to move now
disp:
    ldr   r3, [r0, #0x1C]
    ldr   r2, [r0, #0x18]
    ldr   r12, =ST
    ldr   r12, [r12, #oQ]
    cmp   r12, #0
    bxeq  lr
    push  {r4}
    ldr   r12, [r12, #4]
    quart r2, r12
    quart r3, r12
    pop   {r4}
    bx    lr

@ ---- 020A6898, was bl 020A68A0 (r1 = speed): the same quarter, when the movement is applied
apply:
    ldr   r12, =ST
    ldr   r12, [r12, #oQ]
    cmp   r12, #0
    ldreq pc, =0x020A68A1
    push  {r4, r5, r6, lr}
    sub   sp, sp, #8
    ldr   r12, [r12, #4]
    ldr   r3, [r1]
    ldr   r5, [r1, #4]
    quart r3, r12
    quart r5, r12
    str   r3, [sp]
    str   r5, [sp, #4]
    mov   r1, sp
    ldr   r3, =0x020A68A1
    add   r4, r0, #0x1F4
    blx   r3
    ldmia r4, {r0, r1}          @ what it really moved: the states read it as a speed, so in units of a whole step
    mov   r0, r0, lsl #2
    mov   r1, r1, lsl #2
    stmia r4, {r0, r1}
    add   sp, sp, #8
    pop   {r4, r5, r6, pc}

@ ---- 020AD784, was add r0, sp, #0xAC; ldr r0, [r0]: speed of the other body, which pushes too: its quarter
other:
    ldr   r12, =ST
    ldr   r0, [sp, #0xAC]
    ldr   r12, [r12, #oQ]
    cmp   r12, #0
    movne r0, r0, asr #2
    bx    lr

@ ---- 020AD4EA, was bl 020FCD0C (r0 = where): how much the floor drags in a step (conveyor belts: 0.3 or 1.8 units): its quarter
belt:
    push  {r4, r5, r6, lr}
    mov   r5, r0
    ldr   r2, =0x020FCD0D
    blx   r2
    ldr   r12, =ST
    ldr   r12, [r12, #oQ]
    cmp   r12, #0
    beq   1f
    ldr   r12, [r12, #4]
    ldr   r0, [r5]
    ldr   r1, [r5, #4]
    quart r0, r12
    quart r1, r12
    str   r0, [r5]
    str   r1, [r5, #4]
1:  pop   {r4, r5, r6, pc}

@ ---- 020A7200, was blx r2; ldrsh r0, [r4, r6]: a quarter of the turn
turn:
    push  {r5, lr}
    blx   r2
    ldr   r12, =ST
    ldr   r12, [r12, #oQ]
    cmp   r12, #0
    ldrneh r0, [r4, #0xA]
    beq   1f
    ldr   r12, [r12, #4]
    mov   r0, r0, lsl #16
    mov   r0, r0, asr #16
    mul   r5, r0, r12
    add   r0, r5, r0
    mov   r0, r0, asr #2
    sub   r0, r0, r5, asr #2
    strh  r0, [r4, #0xA]
1:  ldrsh r0, [r4, #0xE]
    pop   {r5, pc}

@ ---- the camera's ramps (bl 02024C04, r1 = how much of it) and its countdown (020C64CC, was subs r1, r0, #1; adds r0, r4, #0)
ramp:
    ldr   r12, =ST
    ldr   r12, [r12, #oLIVE]
    cmp   r12, #0
    movne r1, r1, asr #2
    ldr   pc, =0x02024C05
camwait:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    ldr   r12, [r12, #oG]
    cmp   r1, #0
    moveq r12, #3
    cmp   r12, #3
    mov   r1, r0
    subeq r1, r0, #1
    mov   r0, r4
    bx    lr

@ ---- 02060FDC, was bl 0205FE44: what the camera adds to the place of Spider-Man (look ahead, up and down, height; +0xC to
@ +0x28 of its data, r0). Decided once a step, with what he moved in the whole of it; each pass shows a quarter of the change.
@ aimend (02061058, the values are already read): the real ones back, since the states of Spider-Man write them too
    .equ AIM,   0x01FFD000      @ (free ITCM) whose, 1: a quarter is in place of the real ones, the 8 values before, the 8 real
aim:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    ldr   r3, =AIM
    cmp   r1, #0
    streq r1, [r3]
    ldreq pc, =0x0205FE45
    push  {r4, r5, r6, r7, lr}
    mov   r4, r0
    mov   r5, r3
    ldr   r6, [r12, #oG]
    ldr   r7, [r5]
    subs  r7, r7, r4            @ 0: the same as in the pass before
    bne   1f
    cmp   r6, #0
    bne   3f
    bl    aimold
1:  mov   r0, r4
    ldr   r1, =0x0205FE45
    bl    call
    cmp   r7, #0
    strne r4, [r5]
    blne  aimold
3:  add   r0, r4, #0xC
    add   r1, r5, #8
    add   r6, r6, #1
    mov   r7, #8
4:  ldr   r2, [r0]
    str   r2, [r1, #32]
    ldr   r3, [r1], #4
    sub   r2, r2, r3
    mul   r12, r2, r6
    add   r3, r3, r12, asr #2
    str   r3, [r0], #4
    subs  r7, r7, #1
    bne   4b
    mov   r0, #1
    str   r0, [r5, #4]
    pop   {r4, r5, r6, r7, pc}
aimold:
    add   r0, r4, #0xC
    add   r1, r5, #8
    push  {r4, r5, r6, r7}
    ldmia r0!, {r2, r3, r4, r5}
    stmia r1!, {r2, r3, r4, r5}
    ldmia r0, {r2, r3, r4, r5}
    stmia r1, {r2, r3, r4, r5}
    pop   {r4, r5, r6, r7}
    bx    lr
aimend:
    push  {r0, r1, r2, r3, r4}
    ldr   r3, =AIM
    ldr   r1, [r3, #4]
    cmp   r1, #0
    beq   1f
    mov   r1, #0
    str   r1, [r3, #4]
    ldr   r0, [r3]
    add   r0, r0, #0xC
    add   r3, r3, #40
    mov   r4, #8
2:  ldr   r1, [r3], #4
    str   r1, [r0], #4
    subs  r4, r4, #1
    bne   2b
1:  pop   {r0, r1, r2, r3, r4}
    bx    lr

@ ---- 020A6886: bodies thrown keep as speed what they really moved: 4 times the quarter
thrown:
    ldr   r2, =ST
    ldr   r2, [r2, #oQ]
    cmp   r2, #0
    beq   1f
    push  {r6, r7}
    ldr   r3, [r5, r4]
    ldr   r6, [r2, #16]
    rsb   r7, r6, r0, lsl #2
    add   r7, r7, #16
    cmp   r7, #32
    movhi r6, r0, lsl #2
    strhi r6, [r2, #8]
    str   r6, [r2, #16]
    str   r6, [r1, #0x18]
    ldr   r6, [r2, #20]
    rsb   r7, r6, r3, lsl #2
    add   r7, r7, #16
    cmp   r7, #32
    movhi r6, r3, lsl #2
    strhi r6, [r2, #12]
    str   r6, [r2, #20]
    mov   r0, r6
    pop   {r6, r7}
    mov   r2, r1
    bx    lr
1:  mov   r2, r1
    str   r0, [r1, #0x18]
    ldr   r0, [r5, r4]
    bx    lr

@ ---- 020A5278, was bl 020AB9B0: states. The others only at the end of their step; the hero every time.
@ "It has just touched the floor, a wall, the ceiling" (bits 2-4 of +0x270) lasts one movement, and most states look at it
@ once a step: what a quarter found is kept in bits 28-30 (free) and given back in the last one (r5 = data of the character)
tick:
    ldr   r12, =ST
    ldr   r1, [r12, #oHOLD]
    ldr   r2, [r5, #0x270]
    cmp   r1, #0
    andne r3, r2, #0x1C
    orrne r2, r2, r3, lsl #26
    andeq r3, r2, #0x70000000
    orreq r2, r2, r3, lsr #26
    biceq r2, r2, #0x70000000
    str   r2, [r5, #0x270]
    ldr   r2, [r12, #oHERO]
    cmp   r1, #0
    cmpne r2, #1
    bxne  lr
    ldr   pc, =0x020AB9B1
@ 020AB9BA: ticks of its parts
parts:
    ldr   r0, [r5, r0]
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    orrs  r0, r0, r12
    bx    lr
@ 0209929E: age of a button in the queue
age:
    ldr   r1, =ST
    ldr   r1, [r1, #oHOLD]
    cmp   r1, #0
    addeq r0, r0, #1
    strb  r0, [r4, #0x16]
    bx    lr
@ 0209937C: time a button has been held
held:
    ldr   r4, =ST
    ldr   r4, [r4, #oHOLD]
    rsb   r4, r4, #1
    add   r4, r4, r3
    add   r3, r5, r2
    bx    lr
@ 020993D0, 020993EA: time in a direction (+, -)
dirup:
    ldr   r1, =ST
    ldr   r1, [r1, #oHOLD]
    rsb   r1, r1, #1
    add   r1, r0, r1
    cmp   r1, #1
    bx    lr
dirdown:
    ldr   r1, =ST
    ldr   r1, [r1, #oHOLD]
    rsb   r1, r1, #1
    sub   r1, r0, r1
    mov   r0, r6
    bx    lr
@ 020ABA08: total time of the states
total:
    ldr   r1, =ST
    ldr   r1, [r1, #oHOLD]
    cmp   r1, #0
    addeq r0, r0, #1
    str   r0, [r5, r4]
    bx    lr
@ 020ABA12, was bl 020AC768: what each part does once a step (its own counters live there)
listen:
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    cmp   r12, #0
    bxne  lr
    ldr   pc, =0x020AC769
@ 020A5724, was subs r0, r0, #1; strb r0, [r1]: pause of a hit
freeze:
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    cmp   r12, #0
    subeq r0, r0, #1
    strb  r0, [r1]
    bx    lr
@ 020ABA34: time in this state
intime:
    ldr   r1, =ST
    ldr   r1, [r1, #oHOLD]
    rsb   r1, r1, #1
    add   r1, r0, r1
    add   r0, r4, #4
    bx    lr
@ 020ABA54: what the state does with that time; r0 = result
bytime:
    ldr   r12, =ST
    ldr   r12, [r12, #oHOLD]
    cmp   r12, #0
    movne r12, #0
    strne r12, [r0]
    movne r0, r4
    bxne  lr
    push  {r4, lr}
    blx   r3
    mov   r0, r4
    pop   {r4, pc}
@ ---- 020ABFBE: a change of state (r5 = FSM): the character's step starts again
trans:
    push  {r4, lr}
    ldr   r0, [r5, #0xF0]
    ldr   r2, [r0, #0x28]       @ the new state does not see what the old one touched
    ldr   r1, [r2, #0x270]
    bic   r1, r1, #0x70000000
    str   r1, [r2, #0x270]
    mov   r1, #0
    bl    slot
    cmp   r0, #0
    beq   1f
    ldr   r12, =ST
    ldr   r1, [r12, #oQ]
    ldr   r3, [r0, #4]
    cmp   r1, r0
    moveq r1, #3
    movne r1, #0
    addeq r3, r3, #1
    str   r1, [r0, #4]
    mov   r2, r0
    cmp   r3, #0
    ldrne r1, [r5, #0xF0]
    blne  part
1:  pop   {r4, lr}
    add   r0, r4, #0x34
    bx    lr
    .ltorg

@ ======== main loop
@ ---- 0200999C, was bl 02038844: sound, 2D and transfers once a step
present:
    ldr   r12, =ST
    ldr   r0, [r12, #oLIVE]
    ldr   r1, [r12, #oG]
    cmp   r0, #0
    cmpne r1, #3
    ldrne pc, =0x020099C5
    ldr   r1, =SPR
    ldr   r0, [r1, #28]
    mov   r2, #0
    str   r2, [r1, #28]
    cmp   r0, #0
    ldrne pc, =0x02038845
    push  {r4, lr}
    bl    noscene
    pop   {r4, lr}
    ldr   pc, =0x02038845
@ ---- 020099C6: the limiter; one refresh for a quarter
limit:
    ldr   r12, =ST
    ldr   r0, [r12, #oLIVE]
    cmp   r0, #0
    ldreq r0, [r4]
    beq   2f
1:  ldr   r1, [r12, #oTICK]
    ldr   r2, [r12, #oLAST]
    cmp   r1, r2
    movne r0, #2
    bne   2f
    mov   r0, #0
    mcr   p15, 0, r0, c7, c0, 4
    b     1b
2:  cmp   r0, #2
    bx    lr
@ ---- 02009A3E: end of the pass: the game's step counter
count:
    push  {r4, r5}
    ldr   r12, =ST
    ldr   r3, =PAD
    ldr   r4, [r12, #oTICK]
    str   r4, [r12, #oLAST]
    ldr   r1, [r12, #oLIVE]
    ldr   r2, [r12, #oG]
    cmp   r1, #0
    cmpne r2, #0
    bne   1f
    mov   r4, #0                @ what runs once a step has already seen those
    str   r4, [r12, #oACC]
    ldrh  r4, [r3, #4]
    str   r4, [r12, #oHPREV]
    ldr   r5, =TOUCH
    ldr   r4, [r5, #8]
    str   r4, [r12, #oTPREV]
    ldr   r4, [r5, #12]
    str   r4, [r12, #oTPREV + 4]
1:  ldrh  r4, [r3, #6]
    ldrh  r5, [r12, #oACC]
    orr   r4, r4, r5
    strh  r4, [r12, #oACC]
    ldrh  r4, [r3, #8]
    ldrh  r5, [r12, #oACC + 2]
    orr   r4, r4, r5
    strh  r4, [r12, #oACC + 2]
    cmp   r1, #0
    addne r2, r2, #1
    andne r2, r2, #3
    strne r2, [r12, #oG]
    mov   r4, #0
    str   r4, [r12, #oLIVE]
    cmp   r1, #0
    moveq r2, #0
    ldr   r1, [r0, #4]
    cmp   r2, #0
    addeq r1, r1, #1
    pop   {r4, r5}
    bx    lr
@ ---- 020EFA20, was bl 0200890C: menus and lower screen, once a step
menus:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    ldr   r2, [r12, #oG]
    cmp   r1, #0
    cmpne r2, #0
    bxne  lr
    push  {r4, lr}
    mov   r4, r0
    bl    viewon
    mov   r0, r4
    ldr   r1, =0x0200890D
    bl    call
    pop   {r4, lr}
    b     viewoff
@ ---- 020CF32E, was bl 020F9DE4: voices
voices:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    ldr   r2, [r12, #oG]
    cmp   r1, #0
    cmpne r2, #0
    bxne  lr
    ldr   pc, =0x020F9DE5

@ ---- 020F2BE0, was ldr r1, [r5]; movs r0, #0xFF: the time played, saved with the game, counts steps
clock:
    ldr   r12, =ST
    ldr   r1, [r12, #oLIVE]
    ldr   r2, [r12, #oG]
    cmp   r1, #0
    cmpne r2, #0
    ldr   r1, [r5]
    mov   r0, #0xFF
    bxeq  lr
    ldr   pc, =0x020F2BF9

@ ---- hooks in ITCM, that a code cannot reach
install:
    ldr   r12, =ST
    ldr   r0, =0x01FFAA44
    ldr   r1, [r0]
    ldr   r2, =0xE12FFF32
    cmp   r1, r2
    bxne  lr
    adr   r0, itab
1:  ldmia r0!, {r1, r2}
    cmp   r1, #0
    movne r3, r2, lsr #16
    strhne r2, [r1]
    strhne r3, [r1, #2]
    bne   1b
    mov   r0, #1
    str   r0, [r12, #oINST]
    bx    lr
    .macro armbl at, to
    .word \at, 0xEB000000 + (((\to - _start + 0x02000000 - \at - 8) >> 2) & 0xFFFFFF)
    .endm
itab:
    .word 0x01FFA766, 0xE800F000 + ((((gate - _start + 0x02000000 - 0x01FFA768) >> 12) & 0x7FF)) + (((((gate - _start + 0x02000000 - 0x01FFA768) >> 1) & 0x7FE)) << 16)
    armbl 0x01FFA834, ctrl
    armbl 0x01FFAA44, vel
    armbl 0x01FFA978, ended
    armbl 0x01FFA9D4, looped
    armbl 0x01FFAACC, anim
    armbl 0x01FFAD44, disp
    .word 0x01FFAD48, 0xE1A00000
    .word 0, 0
    .ltorg
