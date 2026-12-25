@ Play at 120 steps a second.
@
@ A step of the original, for each object: [before moving, move] [touch walls and others] [react, decide]. Here it is cut in
@ the middle: an extra half step (HALF = 1) goes before each STEP of the game:
@   half 1: animations, camera, and for each object: the first half of its move, walls, reactions. The player also decides,
@           when a button changed since the last step
@   half 2: the game's own STEP: the other half of the move and of the animation, and everything else as it was
@ One function moves everything (integrate) and one advances all animations (anim_adv): they know which half is due. What an
@ object did in half 1 it does not do again in half 2. An object that was not in half 1 (new ones) moves whole in half 2.

@ Called from frame with r4 = DATA, r5 = VCOUNTER, r8 = argument of STEP, when the last step was play and there is 120 Hz.
play_frame:
    ldr   r7, =PAD
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #3
    beq   1f
    mov   r0, #3
    str   r0, [r4, #MODE - DATA]
    bl    itcm_sites
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    str   r0, [r4, #SNAP_OK - DATA]
    ldr   r0, [r5]
    str   r0, [r4, #DUE - DATA]
    ldr   r0, [r7, #4]
    str   r0, [r4, #KEYS - DATA]
1:  mov   r0, #0
    str   r0, [r4, #DECIDED - DATA]
    str   r0, [r4, #PLAYING - DATA]
    str   r0, [r4, #IN_STEP - DATA]
    str   r0, [r4, #HALVED_N - DATA]
    str   r0, [r4, #HALVED_P - DATA]
    str   r0, [r4, #MOVED_N - DATA]
    str   r0, [r4, #MOVED_P - DATA]
    @ two VBlanks for a step. Behind: leave the extra half out, the STEP alone takes one
    ldr   r1, [r5]
    ldr   r2, [r4, #DUE - DATA]
    subs  r3, r1, r2
    movmi r2, r1
    cmp   r3, #4
    movgt r2, r1
    movgt r3, #0
    add   r2, r2, #2
    str   r2, [r4, #DUE - DATA]
    cmp   r3, #0
    bgt   2f
    ldr   r0, [r7, #4]
    ldr   r1, [r4, #KEYS - DATA]
    eor   r0, r0, r1
    str   r0, [r4, #KEYS_NEW - DATA]
    bl    lines_left
    str   r0, [r4, #T0 - DATA]
    mov   r0, #1
    str   r0, [r4, #HALF - DATA]
    ldr   r6, [r7, #8]          @ released and pressed: the STEP has to see them too
    ldr   r9, [r7, #0xC]
    mov   r0, r8
    ldr   r12, =STEP
    blx   r12
    mov   r0, #0
    str   r0, [r4, #HALF - DATA]
    str   r0, [r4, #PLAYING - DATA]
    mov   r0, #4
    bl    late_play
    mov   r0, r7
    ldr   r12, =READ_PAD
    blx   r12
    ldr   r0, [r7, #8]
    str   r0, [r4, #RELEASED - DATA]
    orr   r0, r0, r6
    str   r0, [r7, #8]
    ldr   r0, [r7, #0xC]
    str   r0, [r4, #PRESSED - DATA]
    orr   r0, r0, r9
    str   r0, [r7, #0xC]
2:  ldr   r0, [r7, #4]
    str   r0, [r4, #KEYS - DATA]
    bl    lines_left
    str   r0, [r4, #T0 - DATA]
    mov   r0, r8
    ldr   r12, =STEP
    blx   r12
    ldr   r0, =SPEED_REG
    mov   r1, #2
    str   r1, [r0]
    mov   r0, #0
    bl    late_play
    pop   {r4-r10, lr}
    bx    lr

@ Codes cannot write the ITCM: the calls from there are put in place here.
itcm_sites:
    adr   r0, 2f
    adr   r3, 3f
1:  ldmia r0!, {r1, r2}
    movs  r12, r1, lsl #31      @ odd: `b`, else `bl`
    bic   r1, r1, #1
    sub   r2, r2, r1
    sub   r2, r2, #8
    mov   r2, r2, lsl #6
    mov   r2, r2, lsr #8
    orreq r2, r2, #0xEB000000
    orrne r2, r2, #0xEA000000
    str   r2, [r1]
    cmp   r0, r3
    blo   1b
    bx    lr
2:  .word 0x01FFB454, obj_step
    .word 0x01FF8498, still
    .word 0x01FF84CC, note_solid
    .word 0x01FF851C, decide
    .word 0x01FF84F4, keep_place
    .word 0x01FFDA1C, note_actor
    .word 0x01FFDB9C, add_4
    .word 0x01FFDBB0, place_lag
    .word 0x01FFC648, hold      @ rotations, moves
    .word 0x01FFC8D4, hold
    .word 0x01FFC9A8, hold
    .word 0x01FFC724 + 1, hold_2
    .word 0x01FFC800 + 1, hold_3
3:

@ Site 0x02028EC8 (`blx r1`): the logic of a step. r0, r1 = object, function
logic:
    ldr   r12, =DATA
    ldr   r2, [r12, #HALF - DATA]
    cmp   r2, #0
    bne   half_step
    ldr   r2, [r12, #SNAP_OK - DATA]
    cmp   r2, #0
    bxeq  r1
    push  {r0, r1, r4, lr}      @ the camera as the last STEP left it
    mov   r2, #0
    str   r2, [r12, #SNAP_OK - DATA]
    ldr   r0, =SNAP
    ldr   r1, [r12, #CAM - DATA]
    add   r1, r1, #0x1CC
    mov   r2, #CAM_SIZE
    bl    copy
    ldr   r1, =CAM_VARS
    mov   r2, #CAM_VARS_SIZE
    bl    copy
    pop   {r0, r1, r4, lr}
    bx    r1

copy:                           @ r0 -> r1, r2 bytes, a multiple of 16
    push  {r4, r5, r6, lr}
1:  ldmia r0!, {r3-r6}
    subs  r2, r2, #16
    stmia r1!, {r3-r6}
    bgt   1b
    pop   {r4, r5, r6, lr}
    bx    lr

half_step:
    push  {r4-r11, lr}
    mov   r4, r12
    ldr   r9, [r4, #LEVEL - DATA]
    add   r10, r9, #0x10        @ the level's list of things: a ring of (thing, next)
    ldr   r5, [r9, #0x14]
1:  cmp   r5, r10
    beq   3f
    ldmia r5, {r0, r5}
    ldr   r1, [r0]
    ldr   r1, [r1, #8]
    ldr   r2, =UPDATE_MODEL
    cmp   r1, r2
    bne   2f
    blx   r1
    b     1b
2:  ldr   r2, =UPDATE_CAMERA
    cmp   r1, r2
    bleq  half_camera
    b     1b
3:  ldr   r0, [r9, #0x44]
    ldr   r0, [r0, #0x24]
    cmp   r0, #0
    beq   4f
    mov   r0, r9
    ldr   r12, =FAR_SCROLL
    blx   r12
4:  ldr   r9, =GROUPS
    ldr   r9, [r9]
    ldr   r10, =ACTORS
    ldr   r11, [r4, #ACTORS_N - DATA]
    add   r11, r10, r11, lsl #2 @ what moved in the last step, in the same order
    mov   r8, #10
5:  ldr   r7, [r9, #4]!
    ldr   r7, [r7, #4]
    ldr   r6, [r7, #0xC]
    ldr   r7, [r7, #4]
6:  subs  r6, r6, #1
    bmi   7f
    cmp   r10, r11
    bhs   8f
    ldr   r0, [r7], #4
    ldr   r1, [r10]
    bic   r2, r1, #1
    cmp   r2, r0
    bne   6b
    add   r10, r10, #4
    ldrb  r2, [r0, #0x1C]
    tst   r2, #1                @ on its way out
    bne   6b
    bl    half_object
    b     6b
7:  subs  r8, r8, #1
    bne   5b
8:  pop   {r4-r11, lr}
    bx    lr

@ r0 = object, r1 = its entry (bit 0: an actor with a model of its own)
half_object:
    push  {r5, lr}
    mov   r5, r0
    ldr   r2, [r5, #0x4C]
    ldr   r3, [r5, #0x50]
    push  {r2, r3}
    ldr   r2, [r4, #MOVED_N - DATA]
    ldr   r3, =MOVED
    str   r0, [r3, r2, lsl #2]
    add   r2, r2, #1
    str   r2, [r4, #MOVED_N - DATA]
    mov   r2, #1
    str   r2, [r4, #SPLIT - DATA]
    tst   r1, #1
    beq   2f
    bl    half_actor
    ldr   r1, [r5]
    ldr   r2, [r1, #0x68]
    ldr   r3, =PLAYER_REACT
    cmp   r2, r3
    bne   9f
    mov   r0, r5                @ the player: where the camera has to look
    ldr   r1, [r1, #0x14C]
    blx   r1
    b     9f
2:  ldr   r12, =UPDATE_SOLID
    blx   r12
    ldr   r0, [r5]
    ldr   r0, [r0, #8]
    ldr   r1, =UPDATE_CAR
    cmp   r0, r1
    moveq r0, r5
    ldreq r12, =PLACE_MODEL
    blxeq r12
9:  pop   {r2, r3}
    ldr   r1, [r4, #KIDS_N - DATA]
    cmp   r1, #0
    beq   6f
    push  {r6-r11}
    ldr   r6, =KIDS
    add   r7, r6, r1, lsl #4
    ldr   r8, [r5, #0x4C]       @ what the object carries goes as far as it
    sub   r8, r8, r2
    ldr   r9, [r5, #0x50]
    sub   r9, r9, r3
4:  ldmia r6, {r0, r1, r2}
    add   r6, r6, #16
    cmp   r1, r5
    bne   5f
    ldr   r1, [r0]
    cmp   r1, r2                @ still there?
    bne   5f
    ldr   r10, [r0, #0x4C]
    ldr   r11, [r0, #0x50]
    push  {r0, r12}
    add   r1, r10, r8
    str   r1, [r0, #0x4C]
    add   r1, r11, r9
    str   r1, [r0, #0x50]
    bl    kid_look
    pop   {r0, r12}
    str   r10, [r0, #0x4C]      @ the object puts it in its place in the STEP
    str   r11, [r0, #0x50]
5:  cmp   r6, r7
    blo   4b
    pop   {r6-r11}
6:  pop   {r5, lr}
    bx    lr

@ The end of the update of an actor: its animation and matrices.
kid_look:
    push  {r3, r4, r5, lr}
    sub   sp, sp, #0x10
    mov   r5, r0
    ldr   pc, =ACTOR_LOOK

@ The update of an actor without its first call, an event by the clock that the STEP does.
half_actor:
    push  {r3, r4, r5, lr}
    sub   sp, sp, #0x10
    mov   r5, r0
    ldr   pc, =UPDATE_ACTOR + 0x10

@ The camera goes half of the way, with half the strength of its filters. The STEP starts again from where it was.
half_camera:
    push  {r5, r6, r7, lr}
    mov   r5, r0
    ldr   r1, [r5, #4]
    add   r1, r5, r1, lsl #2
    ldr   r6, [r1, #8]
    str   r6, [r4, #CAM - DATA]
    add   r0, r6, #0x1CC
    ldr   r1, =SNAP
    mov   r2, #CAM_SIZE
    bl    copy
    ldr   r0, =CAM_VARS
    mov   r2, #CAM_VARS_SIZE
    bl    copy
    mov   r0, #1
    str   r0, [r4, #SNAP_OK - DATA]
    ldr   r6, [r6, #0x470]
    adr   r7, 3f
1:  ldrh  r1, [r7], #2
    cmp   r1, #0
    beq   2f
    ldr   r0, [r6, r1]
    cmp   r0, #0x1000
    bge   1b
    mul   r2, r0, r0
    mov   r0, r0, asr #1
    add   r0, r0, r2, lsr #15
    str   r0, [r6, r1]
    b     1b
2:  ldr   r7, =CAM_VARS             @ the other one in the picture, in a boss fight: halfway of its last move
    ldr   r7, [r7, #0x64]
    ldr   r1, [r4, #CAM_LAG - DATA]
    cmp   r7, r1
    movne r7, #0
    cmp   r7, #0
    beq   4f
    ldr   r6, [r7, #0x4C]
    ldr   r1, [r4, #CAM_LAG + 4 - DATA]
    sub   r1, r6, r1, asr #1
    str   r1, [r7, #0x4C]
4:  mov   r0, r5
    ldr   r12, =UPDATE_CAMERA
    blx   r12
    cmp   r7, #0
    strne r6, [r7, #0x4C]
    pop   {r5, r6, r7, lr}
    bx    lr
3:  .hword 0x2C, 0x34, 0x6C, 0x70, 0x74, 0x7C, 0x80, 0x84, 0xA0, 0xB0, 0xE0, 0x114, 0x13C, 0   @ 0xE0: what the camera drops a step after a fall
    .align 2

@ Site 0x0200B284 (first instruction): in half 1 the parameter goes half of the way and the speed stays for the STEP
tween:
    ldr   r12, =DATA
    ldr   r12, [r12, #HALF - DATA]
    cmp   r12, #0
    bne   1f
2:  push  {r3, r4, r5, r6, r7, r8, r9, lr}
    ldr   pc, =TWEEN + 4
1:  push  {r4, r5, r6, r7, r8, lr}
    ldr   r4, [r0, #4]
    add   r4, r1, r4
    ldr   r5, [r4]
    mov   r6, r0
    ldr   r7, [r0, #0x18]
    bl    2b
    str   r7, [r6, #0x18]
    ldr   r1, [r4]
    add   r1, r1, r5
    mov   r1, r1, asr #1
    str   r1, [r4]
    pop   {r4, r5, r6, r7, r8, pc}

@ Site 0x02052AE0 (`bl` UPDATE_ALL): the level updates its objects, so this step is play. r5 = level
play_objects:
    push  {r4, lr}
    ldr   r4, =DATA
    mov   r0, #1
    str   r0, [r4, #PLAYING - DATA]
    str   r5, [r4, #LEVEL - DATA]
    mov   r0, #0
    str   r0, [r4, #ACTORS_N - DATA]
    str   r0, [r4, #KIDS_N - DATA]
    ldr   r12, =UPDATE_ALL
    blx   r12
    pop   {r4, lr}
    bx    lr

@ Site 0x0208C40C (`push {r4, lr}`): the level's object groups are destroyed: nothing of it for the next half step.
@ It happens at the end of a step that did play, when a part of a mission ends.
place_gone:
    push  {r4, lr}
    ldr   r12, =DATA
    mov   r1, #0
    str   r1, [r12, #PLAYING - DATA]
    str   r1, [r12, #SNAP_OK - DATA]
    str   r1, [r12, #ACTORS_N - DATA]
    str   r1, [r12, #KIDS_N - DATA]
    str   r1, [r12, #CAM_LAG - DATA]
    ldr   pc, =PLACE_GONE + 4

@ Site 0x01FFB454 (`blx r1`): one object of a group in the STEP. Notes what moves, for the next half step.
obj_step:
    push  {r4, r5, r6, lr}
    ldr   r4, =DATA
    mov   r5, r0
    mov   r2, #0
    str   r2, [r4, #KIND - DATA]
    str   r5, [r4, #CUR - DATA]
    mov   r6, #0                @ was it in half 1?
    ldr   r3, =MOVED
    ldr   r2, [r4, #MOVED_P - DATA]
    ldr   r12, [r4, #MOVED_N - DATA]
1:  cmp   r2, r12
    bhs   2f
    ldr   r0, [r3, r2, lsl #2]
    add   r2, r2, #1
    cmp   r0, r5
    bne   1b
    mov   r6, #1
    str   r2, [r4, #MOVED_P - DATA]
2:  str   r6, [r4, #SPLIT - DATA]
    mov   r0, r5
    blx   r1
    ldr   r0, =CAM_VARS
    ldr   r0, [r0, #0x64]
    cmp   r0, r5
    bne   3f
    add   r1, r4, #LAG - DATA
    ldmia r1, {r0, r2, r3}
    cmp   r0, #0
    moveq r2, #0
    moveq r3, #0
    add   r1, r4, #CAM_LAG - DATA
    stmia r1, {r5}
    str   r2, [r1, #4]
    str   r3, [r1, #8]
3:  mov   r0, #0
    str   r0, [r4, #SPLIT - DATA]
    str   r0, [r4, #CUR - DATA]
    str   r0, [r4, #LAG - DATA]
    ldr   r0, [r4, #KIND - DATA]
    cmp   r0, #0
    ldrne r2, [r4, #MODE - DATA]
    cmpne r2, #2                @ the step before: its tables are in use
    beq   9f
    tst   r0, #2
    orrne r1, r5, #1
    moveq r1, r5
    ldreq r2, [r5, #0xA4]       @ no speed, no model: nothing to do in half 1
    cmpeq r2, #0
    beq   9f
    ldr   r2, [r4, #ACTORS_N - DATA]
    cmp   r2, #ACTORS_MAX
    bhs   9f
    ldr   r3, =ACTORS
    str   r1, [r3, r2, lsl #2]
    add   r2, r2, #1
    str   r2, [r4, #ACTORS_N - DATA]
9:  pop   {r4, r5, r6, lr}
    bx    lr

@ Site 0x01FF8498 (`ldr r0, [r4, #0x14]`), after moving: what has no speed does not collide in half 1. The original looks
@ for contacts once after an object is put somewhere: twice, and the first pushes it out and the second finds nothing.
still:
    ldr   r12, =DATA
    ldr   r1, [r12, #HALF - DATA]
    cmp   r1, #0
    ldr   r0, [r4, #0x14]
    bxeq  lr
    ldr   r1, [r4, #0xA4]
    cmp   r1, #0
    ldrne r2, [r1, #0x10]
    ldrne r3, [r1, #0x28]
    orrnes r2, r2, r3
    bxne  lr
    ldr   pc, =UPDATE_SOLID + 0xA4      @ to `decide`

@ Site 0x01FF84CC (`bl`), in the update of everything solid
note_solid:
    ldr   r12, =DATA
    ldr   r1, [r12, #CUR - DATA]
    cmp   r1, r0
    ldreq r1, [r12, #KIND - DATA]
    orreq r1, r1, #1
    streq r1, [r12, #KIND - DATA]
    ldr   r12, =COLLIDE
    bx    r12

@ Site 0x01FF84F4 (`ldr r1, [r4, #0x4C]` and the 3 after it): keeps the place, to know in the next step how far it went.
@ Not in half 1: the way is a whole step's when the object decides with it.
keep_place:
    ldr   r12, =DATA
    ldr   r1, [r12, #HALF - DATA]
    cmp   r1, #0
    ldreq r1, [r4, #0x4C]
    streq r1, [r4, #0x54]
    ldreq r1, [r4, #0x50]
    streq r1, [r4, #0x58]
    add   pc, lr, #12

@ Site 0x01FFDA1C (`bl`), in the update of an actor
note_actor:
    ldr   r12, =DATA
    ldr   r1, [r12, #CUR - DATA]
    cmp   r1, r0
    ldreq r1, [r12, #KIND - DATA]
    orreq r1, r1, #2
    streq r1, [r12, #KIND - DATA]
    beq   1f
    cmp   r1, #0                @ not the object of now: something that it carries
    ldrne r2, [r12, #HALF - DATA]
    eornes r2, r2, #1
    beq   1f
    ldr   r2, [r12, #KIDS_N - DATA]
    cmp   r2, #KIDS_MAX
    addlo r3, r2, #1
    strlo r3, [r12, #KIDS_N - DATA]
    ldrlo r3, =KIDS
    addlo r3, r3, r2, lsl #4
    strlo r0, [r3]
    strlo r1, [r3, #4]
    ldrlo r2, [r0]
    strlo r2, [r3, #8]
1:  ldr   r12, =CLOCK_EVENT
    bx    r12

@ Site 0x01FF851C (`blx r1`): an object decides, once a step. The player, when a button changed, does it in half 1: a button is
@ seen by the next picture. Then not in half 2, for its counters to go on by one a step, but if another button changed since.
decide:
    ldr   r12, =DATA
    ldr   r2, [r12, #HALF - DATA]
    cmp   r2, #0
    beq   1f
    ldr   r2, [r12, #KEYS_NEW - DATA]
    bics  r2, r2, #0xC          @ Start and Select are for the level
    bxeq  lr
    ldr   r2, [r0]
    ldr   r2, [r2, #0x68]
    ldr   r3, =PLAYER_REACT
    cmp   r2, r3
    bxne  lr
    str   r0, [r12, #DECIDED - DATA]
    bx    r1
1:  ldr   r2, [r12, #DECIDED - DATA]
    cmp   r2, r0
    bne   lag
    mov   r2, #0
    str   r2, [r12, #DECIDED - DATA]
    ldr   r3, [r12, #PRESSED - DATA]
    ldr   r2, [r12, #RELEASED - DATA]
    orr   r12, r2, r3
    bics  r12, r12, #0xC
    bxeq  lr
    push  {r4-r6, lr}           @ only what changed since then: a press counts once
    ldr   r4, =PAD
    ldr   r5, [r4, #8]
    ldr   r6, [r4, #0xC]
    str   r2, [r4, #8]
    str   r3, [r4, #0xC]
    blx   r1
    str   r5, [r4, #8]
    str   r6, [r4, #0xC]
    pop   {r4-r6, lr}
    bx    lr

@ Some objects are moved by their decision, all at once in the whole step. The picture of that step shows half of that move
@ and the next one, the half step's, the rest: what the game knows of the place does not change.
lag:
    ldr   r2, [r12, #SPLIT - DATA]
    cmp   r2, #0
    bxeq  r1
    ldr   r2, [r12, #CUR - DATA]
    cmp   r2, r0                @ not something that it carries
    bxne  r1
    push  {r4, r5, r6, lr}
    mov   r4, r0
    ldr   r5, [r0, #0x4C]
    ldr   r6, [r0, #0x50]
    blx   r1
    ldr   r12, =LAG
    ldr   r1, [r4, #0x4C]
    subs  r1, r1, r5
    ldr   r2, [r4, #0x50]
    subs  r2, r2, r6
    orrs  r3, r1, r2
    movne r3, r4
    stmia r12, {r3}
    beq   9f
    add   r3, r1, #LAG_MAX      @ further is not a move, it is put somewhere else
    cmp   r3, #LAG_MAX * 2
    addls r3, r2, #LAG_MAX
    cmpls r3, #LAG_MAX * 2
    movhi r3, #0
    strhi r3, [r12]
    str   r1, [r12, #4]
    str   r2, [r12, #8]
9:  pop   {r4, r5, r6, lr}
    bx    lr

@ Site 0x01FFDBB0 (`bl` PLACE_MODEL)
place_lag:
    ldr   r12, =LAG
    ldmia r12, {r1, r2, r3}
    cmp   r1, #0                @ that object, or something that it carries
    ldr   r12, =PLACE_MODEL
    bxeq  r12
    push  {r4, r5, r6, lr}
    mov   r4, r0
    ldr   r5, [r0, #0x4C]
    ldr   r6, [r0, #0x50]
    sub   r2, r5, r2, asr #1
    sub   r3, r6, r3, asr #1
    str   r2, [r0, #0x4C]
    str   r3, [r0, #0x50]
    blx   r12
    str   r5, [r4, #0x4C]
    str   r6, [r4, #0x50]
    pop   {r4, r5, r6, lr}
    bx    lr

@ Site 0x01FFDB9C (`add r0, r0, #4`): a clock of the actor's look, 4 a step
add_4:
    ldr   r12, =DATA
    ldr   r1, [r12, #SPLIT - DATA]
    cmp   r1, #0
    addne r0, r0, #2
    addeq r0, r0, #4
    bx    lr

@ Site 0x02001160 (`ldr r0, [r5, #0xC]`): characters that overlap push each other, once a step: in half 1.
push_count:
    ldr   r0, [r5, #0xC]
    ldr   r12, =DATA
    ldr   r1, [r12, #SPLIT - DATA]
    cmp   r1, #1
    ldreq r1, [r12, #HALF - DATA]
    cmpeq r1, #0
    moveq r0, #0
    bx    lr

@ Sites 0x02033BA8, 0x02033BB8 (`bl` SET_SPEED): an animation ends and its last move goes on as speed: a step's, not half
root_speed:
    ldr   r12, =DATA
    ldr   r2, [r12, #SPLIT - DATA]
    cmp   r2, #0
    movne r1, r1, lsl #1
    str   r1, [r0, #0xC]
    bx    lr

@ Sites 0x02033AA8, 0x02033AB8 (`bl` FRAME_DATA): where an animation has carried its root bone, (+6, +8), by whole frames.
@ In half 1, halfway from where the step before left it. r0 = model, r1 = kind of data, r8 = the player: +0x230, +0x234 = that
root_bone:
    ldr   r12, =DATA
    ldr   r2, [r12, #HALF - DATA]
    cmp   r2, #0
    ldr   r12, =FRAME_DATA
    bxeq  r12
    push  {r4, lr}
    blx   r12
    ldr   r4, =ROOT
    ldrsh r1, [r0, #6]
    ldr   r2, [r8, #0x230]
    add   r1, r1, r2
    mov   r1, r1, asr #1
    strh  r1, [r4, #6]
    ldrsh r1, [r0, #8]
    ldr   r2, [r8, #0x234]
    add   r1, r1, r2
    mov   r1, r1, asr #1
    strh  r1, [r4, #8]
    mov   r0, r4
    pop   {r4, pc}

@ Site 0x020904B4 (first instruction): moves an object. r0 + 4 and + 0x1C: x and y as (3 words as they were set, speed,
@ acceleration, top speed), r1 = place. The original: speed += acceleration, place += speed.
@ The first word of each, which nobody reads, says that half of the move is still due.
integrate:
    ldr   r12, =DATA
    ldr   r2, [r12, #MODE - DATA]
    cmp   r2, #3
    beq   1f
    push  {r3, r4, r5, lr}
    ldr   pc, =MOVE + 4
1:  push  {r4-r11, lr}
    ldr   r8, [r12, #SPLIT - DATA]
    ldr   r10, [r12, #HALF - DATA]      @ 1: a speed set just now starts with half a step
    cmp   r10, #0
    bne   1f
    ldr   r10, [r12, #CUR - DATA]       @ in the whole step only if the player set it in half 1. Else, by the original, whole
    ldr   r11, [r12, #DECIDED - DATA]
    cmp   r10, r11
    moveq r10, #1
    movne r10, #0
1:  add   r5, r0, #4
    mov   r4, r1
    mov   r6, #2
    ldr   r9, =DUE_MARK
    add   r11, r9, #1
2:  mov   r7, #0
    ldr   r0, [r5]
    ldr   r1, =NEW_TAG          @ a speed set in the whole step, after half 1: what it moved then is taken off
    eor   r1, r1, r0
    cmp   r1, #0x10000
    movlo r7, r0, lsl #16
    ldrlo r1, =DATA
    ldrlo r1, [r1, #HALF - DATA]
    cmplo r1, #1                @ (that step has ended: nothing to take off)
    movne r7, r7, asr #16
    moveq r7, #0
    rsb   r7, r7, #0
    push  {r7}
    mov   r7, #0
    cmp   r0, r11
    moveq r3, r8
    movne r3, r10
    cmp   r0, r9
    bne   3f
    ldr   r0, [r5, #0xC]        @ the second half
    sub   r7, r0, r0, asr #1
    ldr   r1, =DATA
    ldr   r1, [r1, #HALF - DATA]
    cmp   r1, #0
    movne r0, r11               @ done in half 1: it moves from the middle of a step to the middle of the next
    str   r0, [r5]
    cmp   r8, #0
    bne   5f
3:  push  {r3}
    mov   r0, r5
    mov   r1, #0x100
    ldr   r12, =SPEED_UP
    blx   r12
    pop   {r3}
    ldr   r0, [r5, #0xC]
    cmp   r8, #0
    cmpne r3, #0
    bne   4f
    cmp   r7, #0                @ the whole step: from the middle of one to the middle of the next
    addeq r7, r7, r0
    addne r7, r7, r0, asr #1
    streq r0, [r5]
    strne r9, [r5]
    b     5f
4:  mov   r7, r0, asr #1
    str   r9, [r5]
5:  ldr   r0, [r4]
    pop   {r1}
    add   r0, r0, r1
    add   r0, r0, r7
    str   r0, [r4], #4
    add   r5, r5, #0x18
    subs  r6, r6, #1
    bne   2b
    pop   {r4-r11, lr}
    bx    lr

@ Site 0x02086150: sets the speed of an axis. Site 0x020860F8: speed, acceleration and top speed.
set_speed:
    push  {lr}
    bl    tag
    str   r1, [r0, #0xC]
    pop   {pc}
set_axis:
    push  {r4, lr}
    bl    tag
    ldr   r4, [r0]
    str   r1, [r0, #0xC]
    str   r2, [r0, #0x10]
    str   r3, [r0, #0x14]
    ldr   r12, =NEW_TAG
    eor   r12, r12, r4
    cmp   r12, #0x10000
    strhs r1, [r0]
    str   r2, [r0, #4]
    str   r3, [r0, #8]
    pop   {r4, pc}
tag:                            @ in the whole step, before the move: remember what half 1 moved
    push  {r1, r2, lr}
    ldr   r12, =DUE_MARK
    ldr   r1, [r0]
    cmp   r1, r12
    ldreq r12, =DATA
    ldreq r1, [r12, #HALF - DATA]
    cmpeq r1, #0
    ldreq r1, [r0, #0xC]
    moveq r1, r1, asr #1
    moveq r1, r1, lsl #16
    moveq r1, r1, lsr #16
    ldreq r12, =NEW_TAG
    orreq r1, r1, r12
    streq r1, [r0]
    pop   {r1, r2, pc}

@ Keys of an animation: (u16 frame, u16 flags, value). Flag 1: keep the value until the next key. With keys on every frame
@ it says nothing at 60, and at 120 the pose would stop every other picture: only believed when the next key is further.
hold:                           @ sites `ldrh r0, [r12, #2]`: r12 = key, r8 = the next one, lr was 0
    mov   r0, lr
    ldrh  lr, [r12]
    ldrh  r1, [r8]
    sub   r1, r1, lr
    cmp   r1, #1
    mov   r1, r0
    ldrneh r0, [r12, #2]
    moveq r0, #0
    mov   lr, #0
    bx    r1
hold_2:                         @ sites `ldrh r0, [lr, #2]`: lr = key, r5 = the next one
    adr   r0, 1f
    b     2f
hold_3:
    adr   r0, 1f + 4
2:  ldr   r0, [r0]
    push  {r0}
    ldrh  r0, [lr]
    ldrh  r1, [r5]
    sub   r1, r1, r0
    cmp   r1, #1
    ldrneh r0, [lr, #2]
    moveq r0, #0
    pop   {pc}
1:  .word 0x01FFC728, 0x01FFC804

@ Site 0x02096C04 (first instruction): a model's step: fades by step, then its animation. r0 = model, r1 = speed
model_step:
    ldr   r12, =DATA
    ldr   r2, [r12, #HALF - DATA]
    cmp   r2, #0
    push  {r3-r7, lr}
    ldreq pc, =MODEL_STEP + 4
    mov   r6, r0
    mov   r5, r1
    ldr   r2, [r6, #0x88]
    mov   r3, #0x14
    mul   r4, r2, r3
    ldr   r2, [r6, r4]
    cmp   r2, #0
    ldrne pc, =MODEL_STEP + 0xA4
    pop   {r3-r7, lr}
    bx    lr

@ Site 0x02096D60 (first instruction): time of an animation += speed (4 = a frame of it a step). r0 = model, r1 = speed
anim_adv:
    ldr   r12, =DATA
    ldr   r2, [r12, #MODE - DATA]
    cmp   r2, #3
    bne   9f
    push  {r4, r5}
    ldr   r5, =HALVED
    ldr   r3, [r12, #HALF - DATA]
    cmp   r3, #0
    beq   1f
    ldr   r2, [r12, #HALVED_N - DATA]
    cmp   r2, #HALVED_MAX
    bhs   7f
    push  {r0-r2, r12, lr}      @ it does not end in half 1: the end is seen by what comes after
    mov   r4, r0
    ldr   r5, [r4, #0xB4]
    ldr   r3, [r4, #0x98]
    cmp   r3, #1
    ldr   r1, [r4, #0x9C]
    bne   3f
    ldrh  r3, [r1, #4]          @ backwards
    sub   r3, r5, r3, lsl #2
    b     4f
3:  ldr   r12, =ANIM_END
    blx   r12
    rsb   r3, r5, r0, lsl #2
    sub   r3, r3, #1
4:  mov   r4, r3
    pop   {r0-r2, r12, lr}
    ldr   r5, =HALVED
    cmp   r4, r1, asr #1
    blt   7f
    str   r0, [r5, r2, lsl #3]
    add   r2, r2, #1
    str   r2, [r12, #HALVED_N - DATA]
    mov   r1, r1, asr #1
    pop   {r4, r5}
    push  {r0, r2, r12, lr}
    bl    9f
    pop   {r0, r2, r12, lr}
    ldr   r3, =HALVED - 4
    ldr   r1, [r0, #0xB4]       @ its time after half 1
    str   r1, [r3, r2, lsl #3]
    bx    lr
1:  ldr   r2, [r12, #HALVED_P - DATA]
    ldr   r3, [r12, #HALVED_N - DATA]
2:  cmp   r2, r3
    bhs   8f
    ldr   r4, [r5, r2, lsl #3]
    add   r2, r2, #1
    cmp   r4, r0
    bne   2b
    str   r2, [r12, #HALVED_P - DATA]
    add   r5, r5, r2, lsl #3
    ldr   r3, [r5, #-4]
    ldr   r2, [r0, #0xB4]
    cmp   r2, r3                @ another animation since then: it starts with a whole step
    subeq r1, r1, r1, asr #1
    b     8f
7:  mov   r1, #0
8:  pop   {r4, r5}
9:  push  {r3, r4, r5, lr}
    ldr   pc, =ANIM_ADV + 4
    .ltorg
