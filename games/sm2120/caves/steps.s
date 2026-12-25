@ Play at 120 steps a second (MODE 3): each step of the original is made in two halves, one picture each.
@
@ PHASE 0 is the first half, 1 the second, 2 a whole step (everywhere else: then the game does what the original does).
@ In both halves: what moves moves half, animations go half as far, the hero reads the buttons and decides, the camera
@ follows, collisions with the scenery, drawing. Once in a pair: counters, clocks, acceleration, contacts between
@ objects and what everybody but the hero decides. So a pair ends where one step of the original does.

@ Site 0x02034BFC (LEVEL_UPDATE, first instruction)
step_half:
    ldr   r12, =PHASE
    ldr   r1, [r12]
    cmp   r1, #2
    eorne r1, r1, #1
    str   r1, [r12]
    push  {r4, lr}
    ldr   pc, =0x02034C00

@ Site 0x02034C20: `bl`, was `str r1, [r0]`: the clock of the level. It is not reached in a pause.
count_level:
    ldr   r12, =GAME_MODE
    ldr   r3, [r12]
    ldr   r12, =PHASE
    cmp   r3, #IN_LEVEL         @ and not in a dialogue: texts and buttons there count steps
    moveq r3, #1
    streq r3, [r12, #PLAYED - PHASE]
    ldr   r12, [r12]
    cmp   r12, #1
    strne r1, [r0]
    bx    lr

@ Counters, once in a pair, with the first half: `bl` in the place of the store.
count_end:                      @ the same, `b`: the last thing its function does
count_01:                       @ str r0, [r1]
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    strne r0, [r1]
    bx    lr
count_02:                       @ str r0, [r2]
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    strne r0, [r2]
    bx    lr
count_12:                       @ str r1, [r2]
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    strne r1, [r2]
    bx    lr
count_23:                       @ str r2, [r3]
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    strne r2, [r3]
    bx    lr
@ Site 0x020476BC: `bl`, was `bl 0x020478B0`: how far the camera shakes now, one side in a step and the other in the next.
@ Once in a pair: the first half goes through the middle, the second arrives where the original is.
shake_half:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    ldr   r1, =SHOOK
    cmp   r12, #1
    ldreq r0, [r1]
    bxeq  lr
    push  {r12, lr}
    ldr   lr, [r1]
    push  {r1, lr}
    ldr   r12, =0x020478B0
    blx   r12
    pop   {r1, r2}
    pop   {r12, lr}
    str   r0, [r1]
    cmp   r12, #0
    addeq r0, r0, r2
    moveq r0, r0, asr #1
    bx    lr
@ Site 0x02038004: `b`, was `str r1, [r0]`: steps done. Sprite films ask if their time has come: with the second half.
count_steps:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    strne r1, [r0]
    bx    lr

@ Site 0x01FFC2D4: `bl`, was `add r0, r0, #4`: quarters of a step that an animation has been on.
count_anim:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #2
    addne r0, r0, #2
    addeq r0, r0, #4
    bx    lr

@ Site 0x0204CE64 (first instruction): (animation, track) -> what the frame says. Track 3 is the sounds. An animation goes a
@ frame a step, so in halves each frame is seen twice: its sounds are for the second half only, as the original's step.
frame_track:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    cmpeq r1, #3
    ldreq r0, =0x02160650       @ the game's own answer for "nothing"
    bxeq  lr
    push  {r4, lr}
    ldr   r12, =0x0204CE68
    bx    r12

@ Site 0x01FFB558: `bl`, was `ldr r1, [r0]`: an object's alarm rings when the level tick, r1, IS its hour. The tick is the
@ same in both halves, so the hour is moved to the past once it has rung.
ring_once:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #2
    subne r1, r1, #1
    strne r1, [r0, #0x35C]
    ldr   r1, [r0]
    bx    lr

@ Site 0x01FFC2A8: `bl`, was `add r0, r1, r0`: the same in slow motion.
count_slow:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    addhi r0, r1, r0
    bxhi  lr
    movlo r0, r0, asr #1
    subeq r0, r0, r0, asr #1
    add   r0, r1, r0
    bx    lr

@ Site 0x0204CFCC: `bl`, was `ldr r2, [r4, #0xB4]`. r4 instance, r1 quarters of a step. The function has pushed {r4, lr}.
@ The first half only goes on: turning back to the start and ending belong to the second, which ends where the step does.
anim_half:
    ldr   r3, =PHASE
    ldr   r3, [r3]
    ldr   r2, [r4, #0xB4]
    cmp   r3, #1
    bxhi  lr
    subeq r1, r1, r1, asr #1
    bxeq  lr
    cmp   r2, #0
    popeq {r4, lr}
    bxeq  lr
    push  {r5, r6}
    mov   r5, r1, asr #1
    ldr   r2, [r4, #0x88]
    cmp   r2, #1
    bhi   3f
    ldr   r6, [r4, #0x94]
    ldr   r1, [r4, #0x8C]
    beq   1f
    mov   r0, r4
    ldr   r12, =0x0204CD94      @ last frame
    blx   r12
    add   r6, r6, r5
    cmp   r6, r0, lsl #2
    movgt r6, r0, lsl #2
    b     2f
1:  ldrh  r0, [r1, #4]
    sub   r6, r6, r5
    cmp   r6, r0, lsl #2
    movlt r6, r0, lsl #2
2:  str   r6, [r4, #0x94]
3:  pop   {r5, r6}
    pop   {r4, lr}
    bx    lr

@ Site 0x0203B524 (first instruction): (body, position). For x and for y: speed goes to its target, position goes on.
@ The speed changes with the first half, the second moves what is left of the whole move.
move_half:
    push  {r4-r8, lr}
    mov   r6, r0
    mov   r5, r1
    ldr   r3, =PHASE
    ldr   r7, [r3]
    ldr   r0, =0x0215B424       @ slow motion
    ldrb  r0, [r0]
    mov   r4, #0x100
    cmp   r0, #0
    ldrne r4, [r6, #0x34]
    add   r8, r6, #4
    bl    move_axis
    add   r5, r5, #4
    add   r8, r6, #0x1C
    bl    move_axis
    pop   {r4-r8, lr}
    bx    lr
move_axis:
    push  {r6, lr}
    cmp   r7, #1
    movne r0, r8
    movne r1, r4
    ldrne r12, =0x02000D34
    blxne r12
    ldr   r0, [r8, #0xC]
    ldr   r3, =PHASE
    ldr   r2, [r3, #PUSHED - PHASE]
    cmp   r2, r8
    bne   1f
    mov   r2, #0
    str   r2, [r3, #PUSHED - PHASE]
    ldr   r2, [r3, #PUSH_BY - PHASE]
    cmp   r7, #1
    subeq r0, r0, r2            @ pushed between the halves: the first moved without it, so does the second
1:  mul   r1, r0, r4
    add   r1, r1, #0x7F
    mov   r1, r1, asr #8
    mov   r2, r1, asr #1
    cmp   r7, #1
    movhi r2, r1
    subeq r2, r1, r2
    ldr   r0, [r5]
    add   r0, r0, r2
    str   r0, [r5]
    pop   {r6, lr}
    bx    lr

@ Sites 0x02028300, 0x02028318: `bl 0x02000DBC` (set a speed): the push up while the jump button is held. Once a pair.
push_once:
    ldr   r12, =PHASE
    ldr   r2, [r12]
    cmp   r2, #1
    bxeq  lr
    ldr   r2, [r0, #0xC]
    sub   r2, r1, r2
    str   r0, [r12, #PUSHED - PHASE]
    str   r2, [r12, #PUSH_BY - PHASE]
    ldr   pc, =0x02000DBC

@ Site 0x01FFA964: `bl 0x01FFA7F0`: a list of which one part is looked at in each step.
slice_once:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #1
    bxeq  lr
    ldr   pc, =0x01FFA7F0

@ Site 0x02034C28: `bl 0x01FFAEF8`: contacts between objects, where the original has them.
contacts:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    bxeq  lr
    ldr   pc, =0x01FFAEF8
@ Site 0x01FF9A00: `b`, was `ldr r0, [r4, #0x268]`: an object forgets its contacts at the end of its step.
contacts_end:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    popeq {r4-r6, lr}
    bxeq  lr
    ldr   r0, [r4, #0x268]
    ldr   pc, =0x01FF9A04

@ Site 0x01FF99EC: `blx r1`: r0 object, r1 its method +0x58, what it decides.
think:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    bxne  r1
    ldr   r12, [r0]
    ldr   r2, =0x02115998       @ the hero
    cmp   r12, r2
    bxeq  r1
    bx    lr

@ Site 0x01FFA924: `blx r1`: r0 object, r1 its method +8, the update. Those with counters or decisions of their own around
@ the common update only do the common one in the first half.
update:
    ldr   r12, =PHASE
    ldr   r12, [r12]
    cmp   r12, #0
    bxne  r1
    adr   r2, 2f
1:  ldr   r12, [r2], #4
    cmp   r12, #0
    ldreq r12, [r2], #4         @ a group ends: who does it for them
    beq   3f
    cmp   r12, r1
    bne   1b
4:  ldr   r12, [r2], #4         @ found: go on to the end of its group
    cmp   r12, #0
    bne   4b
    ldr   r1, [r2]
    bx    r1
3:  ldr   r12, [r2]
    cmp   r12, #0
    bne   1b
    bx    r1
2:  .word 0x02006098, 0x0201D6A4, 0x0202C280, 0x0202F0A4, 0, 0x01FFC0F0
    .word 0x0201C7F0, 0x0201CACC, 0x0201D0F8, 0x0201DC78, 0, 0x0201BD20
    .word 0x0200B6C8, 0x0201BBE8, 0x020361A8, 0x02044F1C, 0x0204E4D8, 0, 0x01FF9968
    .word 0

@ The sites in ITCM: the codes cannot reach it, so the code writes them. Called in every step: a save state can bring
@ the original's back.
patch_itcm:
    push  {r4, lr}
    adr   r2, 2f
1:  ldr   r1, [r2], #4          @ where
    cmp   r1, #0
    popeq {r4, lr}
    bxeq  lr
    ldmia r2!, {r3, r4}         @ to what, bl or b
    sub   r3, r3, r1
    sub   r3, r3, #8
    mov   r3, r3, lsl #6
    orr   r3, r4, r3, lsr #8
    ldr   r12, [r1]
    cmp   r12, r3
    strne r3, [r1]
    b     1b
2:  .word 0x01FFC2D4, count_anim, 0xEB000000
    .word 0x01FFC2A8, count_slow, 0xEB000000
    .word 0x01FFB558, ring_once, 0xEB000000
    .word 0x01FFA964, slice_once, 0xEB000000
    .word 0x01FF9A00, contacts_end, 0xEA000000
    .word 0x01FF99EC, think, 0xEB000000
    .word 0x01FFA924, update, 0xEB000000
    .word 0
    .ltorg
