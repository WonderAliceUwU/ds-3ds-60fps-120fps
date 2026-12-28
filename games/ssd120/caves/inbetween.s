@ Spider-Man: Shattered Dimensions (USA): real in-between pictures.
@ The logic keeps its 30 steps a second. The game's own scene drawing (0x02018168) runs 4 times a step at 120 Hz
@ (2 at 60 Hz), and every matrix it sends (camera, objects, bones) is placed k/4 of the way from the step before to
@ this one. The last drawing of a step has the game's own values. Nothing the logic reads is changed.
@ Code 0x02000000, state in free ITCM (0x01FFCB00-0x01FFFFFF), table of the step before 0x02001800-0x02003FFF: 16 KB under the ARM9 program,
@ that the game never uses.
    .equ ST,    0x01FFCB00      @ (free ITCM)
    .equ TAB,   0x01FFD800      @ (free ITCM, to its end) 256 entries of 40 bytes
    .equ oMAGIC,0
    .equ oSTEP, 4               @ step number
    .equ oK,    8               @ quarter being drawn, 1-4; 0 out of the drawing
    .equ oMODE, 12              @ 1: the display runs at 120 Hz
    .equ oPHASE,16              @ 1 after the odd refresh of each pair
    .equ oTWICE,0x1C            @ 1: this step has already drawn the scene once, 3: that drawing was left out, 2: the step before was so
    .equ oM43,  0x20            @ scratch 3x4 matrix
    .equ oJNT,  0x60            @ scratch NNS joint result (0x58 bytes)
    .equ LATE,  0x01FFCF00
    .equ SPR,   0x01FFCFE0      @ free ITCM. Sprites drawn (0), moving (4), quarter of the last picture (8), fades (12-24), scene drawn (28)
    .equ DRAWN, 0x02002000      @ per sprite: object, its first word, x | y << 16, first entry | end << 8 | screen << 16
    .equ MOVES, 0x02003000      @ per moving sprite: its entries in the game's copy, in the OAM, dx | dy << 16, how many
    .equ MAGIC, 0x53443132
    .equ REG,   0x04FFFA80      @ WideMelon 120: refresh asked for (x60 Hz); reads 2 if 120 Hz is available
    .equ COUNT, 0x02158078      @ the game's VBlank count since the last step

@ ---- 0x02000000: draw the scene (replaces 0x02018169 in the vtable at 0x02127A08); r0 = scene
@ Comic scenes draw the same thing twice a step, the first time from another place: from the second step on, that first
@ drawing is left out (the second one covers it), and there is time for the pictures in between.
scene:
    ldr   r1, =0x020EFAE7       @ the usual caller
    cmp   lr, r1
    beq   3f
    ldr   r2, =ST
    ldr   r3, [r2, #oTWICE]
    cmp   r3, #2
    moveq r1, #3
    movne r1, #1
    str   r1, [r2, #oTWICE]
    bxeq  lr
    ldr   pc, =0x02018169
3:
    push  {r4, r5, r6, r7, r8, lr}
    mov   r4, r0
    bl    setup
    mov   r7, r0
    ldr   r5, =ST
    cmp   r7, #2                @ 60 Hz: the original's drawing and nothing else
    moveq r0, #0
    streq r0, [r5, #oK]
    streq r0, [r5, #oTWICE]
    ldreq r1, =SPR
    streq r0, [r1, #4]
    moveq r0, r4
    popeq {r4, r5, r6, r7, r8, lr}
    ldreq pc, =0x02018169
    ldr   r1, =SPR
    mov   r0, #1
    str   r0, [r1, #28]
    ldr   r0, [r5, #oLIVE]
    cmp   r0, #0
    ldrne r1, [r5, #oG]
    cmpne r1, #0
    ldreq r0, [r5, #oSTEP]
    addeq r0, r0, #1
    streq r0, [r5, #oSTEP]
    bleq  moves
    ldr   r0, [r5, #oLIVE]      @ the game itself is taking quarters of a step: one drawing
    cmp   r0, #0
    ldrne r0, [r5, #oG]
    addne r0, r0, #1
    strne r0, [r5, #oK]
    bne   whole
    ldr   r0, [r5, #oTWICE]
    tst   r0, #1
    moveq r1, #0
    movne r1, #2
    str   r1, [r5, #oTWICE]
    cmp   r0, #1
    moveq r0, #4                @ really drawn twice
    streq r0, [r5, #oK]
    beq   whole
    bl    since                 @ the logic took half the step or more: only the whole picture is sure to be in time
    cmp   r0, #2
    movhs r0, #4
    strhs r0, [r5, #oK]
    bhs   whole
next:
    bl    since
    add   r0, r0, r7
    cmp   r0, #4
    movhs r0, #4
    str   r0, [r5, #oK]
    beq   whole
    bhi   whole
    ldr   r8, =0x021580B4
    ldr   r8, [r8]
    mov   r0, r8
    ldr   r1, =0x020C8D29       @ reset of the geometry engine
    bl    call
    mov   r0, r4
    ldr   r1, =0x0201818D       @ camera and layers
    bl    call
    ldr   r1, =0x0202DC99       @ wait for the lists to be sent
    bl    call
    ldr   r0, [r8, #0x14]
    ldr   r0, [r0]
    mov   r1, #1
    orr   r0, r1, r0, lsl #1
    ldr   r1, =0x04000540       @ swap
    str   r0, [r1]
    ldr   r0, [r5, #oK]
    ldr   r1, =SPR
    str   r0, [r1, #8]
    mov   r0, #0
    str   r0, [r5, #oK]
    bl    since                 @ (now, not before drawing: a late picture is not shown until the refresh after)
    mov   r6, r0
2:  bl    since                 @ to the next refresh
    cmp   r0, r6
    bne   next
    mov   r0, #0
    mcr   p15, 0, r0, c7, c0, 4
    b     2b
whole:
    mov   r0, r4
    ldr   r1, =0x02018169
    bl    call
    ldr   r0, [r5, #oK]
    ldr   r1, =SPR
    str   r0, [r1, #8]
    mov   r0, #0
    str   r0, [r5, #oK]
    pop   {r4, r5, r6, r7, r8, pc}
call:
    bx    r1

@ ---- every step: 120 Hz if there is (from the title on). Returns the quarters of a step that a refresh lasts
setup:
    push  {r4, r5, r6, r7, r8, lr}
    ldr   r5, =ST
    ldr   r0, [r5, #oMAGIC]
    ldr   r1, =MAGIC
    cmp   r0, r1
    beq   1f
    mov   r2, r5                @ first time: clear state and table
    mov   r3, #0
0:  str   r3, [r2], #4
    cmp   r2, #0x02000000
    blo   0b
    ldr   r2, =DRAWN
    add   r6, r2, #0x2000
0:  str   r3, [r2], #4
    cmp   r2, r6
    blo   0b
    str   r1, [r5, #oMAGIC]
1:  bl    install
    @ A processor too slow for four quarters (ARM9 at x1): 40 long steps more than good ones, and the game goes back
    @ to its own step at 60 Hz for a minute. LATE: balance, refresh of the last step, steps left at 60 Hz
    ldr   r4, =LATE
    ldr   r3, [r4, #8]
    subs  r3, r3, #1
    strpl r3, [r4, #8]
    movpl r0, #1
    bpl   3f
    ldr   r0, [r5, #oLIVE]
    ldr   r1, [r5, #oG]
    cmp   r0, #0
    cmpne r1, #3
    bne   2f
    ldr   r0, [r5, #oTICK]
    ldr   r1, [r4, #4]
    str   r0, [r4, #4]
    sub   r0, r0, r1
    ldr   r1, [r4]
    sub   r0, r0, #6
    cmp   r0, #14               @ 6-20 refreshes instead of 4 (more is a load)
    addlo r1, r1, #1
    blo   0f
    subs  r1, r1, #1
    movmi r1, #0
0:
    cmp   r1, #40
    ldrhs r0, =1800
    strhs r0, [r4, #8]
    movhs r1, #20
    str   r1, [r4]
2:  mov   r0, #2
3:  ldr   r1, =REG
    str   r0, [r1]
    cmp   r0, #2                @ (it reads 2 even when 60 has been asked for)
    ldreq r0, [r1]
    cmp   r0, #2
    moveq r7, #1                @ quarters a refresh lasts: 1 at 120 Hz, 2 at 60 Hz
    movne r7, #2
    moveq r0, #1
    movne r0, #0
    ldr   r1, [r5, #oMODE]
    cmp   r0, r1
    movne r2, #0
    strne r2, [r5, #oPHASE]
    strne r0, [r5, #oMODE]
    ldr   r1, =0x02FE0000       @ VBlank handler in the SDK's table (DTCM)
    ldr   r2, =0x01FF8840
    ldr   r0, [r1]
    cmp   r0, r2
    adreq r0, vblank
    streq r0, [r1]
    mov   r0, r7
    pop   {r4, r5, r6, r7, r8, pc}

@ ---- a step without scene (title, menus): the sprites move in the refreshes before the end of the step
noscene:
    push  {r4, r5, r6, r7, r8, lr}
    bl    setup
    cmp   r0, #2
    ldreq r1, =SPR
    moveq r0, #0
    streq r0, [r1, #4]
    popeq {r4, r5, r6, r7, r8, pc}
    mov   r7, r0
    ldr   r5, =ST
    bl    moves
1:  bl    since
    mov   r6, r0
    add   r0, r0, r7
    ldr   r1, =SPR
    cmp   r0, #4
    movhs r0, #4
    str   r0, [r1, #8]
    bhs   3f
2:  bl    since
    cmp   r0, r6
    bne   1b
    mov   r0, #0
    mcr   p15, 0, r0, c7, c0, 4
    b     2b
3:  pop   {r4, r5, r6, r7, r8, pc}

@ quarters of a step since the last one ended
since:
    ldr   r1, =COUNT
    ldr   r0, [r1]
    ldr   r1, [r5, #oPHASE]
    add   r0, r1, r0, lsl #1
    bx    lr

@ ---- VBlank: at 120 Hz the game only sees one of each two. In the other one only the textures waiting are sent
@ (0x020C8C70 does nothing unless the queue is ready): the first in-between picture already needs them.
vblank:
    ldr   r12, =ST
    ldr   r0, [r12, #oTICK]
    add   r0, r0, #1
    str   r0, [r12, #oTICK]
    ldr   r1, =SPR
    ldr   r0, [r1, #4]
    cmp   r0, #0
    beq   4f
    push  {r12, lr}
    bl    shift
    pop   {r12, lr}
4:  ldr   r1, =SPR + 12
    ldr   r0, [r1]
    ldr   r2, [r1, #8]
    orrs  r0, r0, r2
    beq   5f
    push  {r4, r5, lr}
    mov   r4, r1
    mov   r5, #0x04000000
    orr   r5, r5, #0x6C
    bl    fadeend
    add   r4, r4, #8
    add   r5, r5, #0x1000
    bl    fadeend
    pop   {r4, r5, lr}
    ldr   r12, =ST
5:  ldr   r0, [r12, #oMODE]
    cmp   r0, #0
    beq   3f
    ldr   r0, [r12, #oPHASE]
    eors  r0, r0, #1
    str   r0, [r12, #oPHASE]
    beq   3f
    ldr   r0, =0x021580B4
    ldr   r0, [r0]
    cmp   r0, #0
    ldrne pc, =0x020C8C71
    bx    lr
3:  ldr   pc, =0x01FF8840
    .ltorg

@ ---- sprites of both screens: the entries on screen go towards the place where their object already is.
@ In the VBlank of a picture in between:
shift:
    ldr   r2, [r1, #8]
    cmp   r2, #4
    bxhs  lr
    push  {r4, r5, r6, r7, r8, r9}
    ldr   r1, =MOVES
1:  ldmia r1!, {r3, r4, r5, r6}
    mov   r7, r5, lsl #16
    mov   r7, r7, asr #16
    mul   r7, r2, r7
    mov   r7, r7, asr #2        @ dx
    mov   r8, r5, asr #16
    mul   r8, r2, r8
    mov   r8, r8, asr #2        @ dy
2:  ldrh  r5, [r3]
    add   r9, r5, r8
    and   r9, r9, #0xFF
    bic   r5, r5, #0xFF
    orr   r5, r5, r9
    strh  r5, [r4]
    ldrh  r5, [r3, #2]
    add   r9, r5, r7
    eor   r9, r9, r5
    mov   r9, r9, lsl #23
    eor   r5, r5, r9, lsr #23
    strh  r5, [r4, #2]
    add   r3, r3, #8
    add   r4, r4, #8
    subs  r6, r6, #1
    bne   2b
    subs  r0, r0, #1
    bne   1b
    pop   {r4, r5, r6, r7, r8, r9}
    bx    lr
@ 02011DB6 (bl 0x02010C54): the game draws sprite number r5, r0 = object: note it down
sprdraw:
    push  {r4, r6, r7, lr}
    ldr   r6, =SPR
    mov   r1, #0
    str   r1, [r6, #4]
    cmp   r5, #0
    streq r1, [r6]
    mov   r4, r0
    ldr   r7, [r4, #0x50]
    ldr   r2, =0x02158E29       @ entries used
    mov   r3, #0x900
    orr   r3, r3, #8
    mla   r7, r3, r7, r2
    ldrb  r3, [r7]
    push  {r3}
    ldr   r1, =0x02010C55
    bl    call
    pop   {r3}
    ldrb  r2, [r7]
    subs  r7, r2, r3
    ldrne r1, [r6]
    cmpne r1, #256
    beq   1f
    add   r7, r1, #1
    str   r7, [r6]
    ldr   r7, =DRAWN
    add   r7, r7, r1, lsl #4
    orr   r3, r3, r2, lsl #8
    ldr   r2, [r4, #0x50]
    orr   r3, r3, r2, lsl #16
    str   r3, [r7, #12]
    ldr   r3, [r4]
    str   r4, [r7]
    str   r3, [r7, #4]
    mov   r0, r4
    bl    place
    str   r1, [r7, #8]
1:  pop   {r4, r6, r7, lr}
    bx    lr
place:                          @ r0 = object -> r1 = x | y << 16, pixels
    ldr   r1, [r0, #0x48]
    ldr   r3, [r0, #0x4C]
    mov   r1, r1, lsl #4
    mov   r1, r1, lsr #16
    mov   r3, r3, asr #12
    orr   r1, r1, r3, lsl #16
    bx    lr
@ after the logic of a step: which ones have moved
moves:
    push  {r4, r5, r6, r7, r8, r9, lr}
    ldr   r4, =SPR
    mov   r0, #0
    str   r0, [r4, #4]
    ldr   r5, [r4]
    ldr   r6, =DRAWN
    ldr   r7, =MOVES
    mov   r8, #0
1:  subs  r5, r5, #1
    blt   2f
    ldmia r6!, {r0, r2, r9, r12}
    ldr   r1, [r0]
    cmp   r1, r2                @ still there?
    ldreq r1, [r0, #0x50]
    cmpeq r1, r12, lsr #16
    bne   1b
    bl    place
    cmp   r1, r9
    beq   1b
    mov   r2, r1, lsl #16
    sub   r2, r2, r9, lsl #16
    mov   r2, r2, asr #16       @ dx
    mov   r3, r1, asr #16
    sub   r3, r3, r9, asr #16   @ dy
    add   r1, r2, #72           @ more than 72 pixels: another place, not a movement
    cmp   r1, #144
    addls r1, r3, #72
    cmpls r1, #144
    bhi   1b
    mov   r2, r2, lsl #16
    mov   r2, r2, lsr #16
    orr   r2, r2, r3, lsl #16
    and   r3, r12, #0xFF        @ first entry
    mov   r9, r12, lsr #8
    and   r9, r9, #0xFF
    sub   r9, r9, r3            @ how many
    mov   r12, r12, lsr #16
    mov   r0, #0x07000000
    add   r0, r0, r12, lsl #10
    add   r1, r0, r3, lsl #3
    mov   r0, #0x900
    orr   r0, r0, #8
    mul   r12, r0, r12
    ldr   r0, =0x02158524
    add   r0, r0, r12
    add   r0, r0, r3, lsl #3
    mov   r3, r9
    stmia r7!, {r0, r1, r2, r3}
    add   r8, r8, #1
    b     1b
2:  str   r8, [r4, #4]
    pop   {r4, r5, r6, r7, r8, r9, pc}
    .ltorg

@ ---- fades: 2 levels of brightness a step; the one in the middle is shown for half the step. r0 = register, r1 = level
@ (0200846C, 02008476; at SPR + 12, per screen: refreshes left, level to end in)
fade:
    push  {r4, r5, r6, lr}
    mov   r4, r0
    mov   r5, r1
    ldr   r6, =SPR + 12
    tst   r0, #0x1000
    addne r6, r6, #8
    mov   r1, #0
    str   r1, [r6]
    ldr   r1, =ST
    ldr   r1, [r1, #oMODE]
    cmp   r1, #0
    beq   1f
    ldr   r1, =0x0210AE65
    bl    call
    add   r1, r0, r5
    subs  r0, r5, r0
    rsbmi r0, r0, #0
    cmp   r0, #2
    bne   1f
    str   r5, [r6, #4]
    str   r0, [r6]
    mov   r5, r1, asr #1
1:  mov   r0, r4
    mov   r1, r5
    ldr   r2, =0x0210AE41
    bl    call2
    pop   {r4, r5, r6, lr}
    bx    lr
fadeend:                        @ in the VBlank
    ldr   r0, [r4]
    subs  r0, r0, #1
    bxmi  lr
    str   r0, [r4]
    bxne  lr
    ldr   r1, [r4, #4]
    mov   r0, r5
    ldr   r2, =0x0210AE41
call2:
    bx    r2
@ 0200848C, 02008494: the game asks for the level: the one it wrote
fadeget:
    ldr   r1, =SPR + 12
    tst   r0, #0x1000
    addne r1, r1, #8
    ldmia r1, {r2, r3}
    cmp   r2, #0
    movne r0, r3
    bxne  lr
    ldr   pc, =0x0210AE65

@ ---- camera: hook at 0x0201AF76 (bl 0x0202DEE0), after the view matrix is written
camera:
    push  {r4, lr}
    ldr   r12, =ST
    ldr   r0, [r12, #oK]
    cmp   r0, #0
    ldrne r1, =0x0215E27C
    movne r2, r1
    movne r0, #1
    blne  lerp43
    pop   {r4, lr}
    ldr   r12, =0x0202DEE1
    bx    r12

@ ---- camera shaking (020C6434): one shake a step, as in the original, also when the camera moves every quarter
shake:
    ldr   r12, =ST
    ldr   r2, [r12, #oLIVE]
    cmp   r2, #0
    ldrne r2, [r12, #oG]
    cmpne r2, #0
    ldr   r3, =SPR - 16
    ldmiane r3, {r1, r2, r12}
    stmiane r0, {r1, r2, r12}
    bxne  lr
    push  {r0, r3, r4, lr}
    ldr   r2, =0x020C6721
    bl    call2
    pop   {r0, r3, r4, lr}
    ldmia r0, {r1, r2, r12}
    stmia r3, {r1, r2, r12}
    bx    lr

@ ---- matrix of an object: hook at 0x020242CC (adds r4,#8; adds r0,r4,#0)
object:
    add   r4, r4, #8
    mov   r0, r4
    ldr   r12, =ST
    ldr   r3, [r12, #oK]
    cmp   r3, #0
    bxeq  lr
    push  {r4, lr}
    mov   r1, r4
    add   r2, r12, #oM43
    bl    lerp43
    pop   {r4, lr}
    bx    lr

@ ---- position of a sprite in the scene: hook at 0x02018DB6, reads it from the object, not from the matrix returned
sprite:
    ldr   r3, [sp, #4]
    ldr   r0, [r3, #0x0C]
    str   r0, [sp, #0x78]
    ldr   r0, [r3, #0x10]
    str   r0, [sp, #0x7C]
    ldr   r0, [r3, #0x14]
    str   r0, [sp, #0x80]
    bx    lr

@ ---- bone: hook at 0x0202F3E4 (ldr r0,[r0]; ldr r1,[r1]; blx r1); r5 = NNSG3dRS
bone:
    ldr   r0, [r0]
    ldr   r1, [r1]
    ldr   r12, =ST
    ldr   r3, [r12, #oK]
    cmp   r3, #0
    bxeq  r1
    ldr   r2, [r5, #4]          @ render object
    ldr   r3, [r2, #0x10]       @ no joint animation: a fixed pose
    cmp   r3, #0
    bxeq  r1
    push  {r1, r4, r5, r6, r7, lr}
    mov   r4, r0
    ldrb  r3, [r5, #0xAE]       @ node
    mov   r2, r2, lsl #10
    orr   r5, r3, r2, lsr #4
    orr   r5, r5, #0x40000000
    add   r6, r12, #oJNT
    mov   r12, r6
    ldmia r4!, {r0, r1, r2, r3, r7, lr}
    stmia r12!, {r0, r1, r2, r3, r7, lr}
    mov   r7, r0
    ldmia r4!, {r0, r1, r2, r3}
    stmia r12!, {r0, r1, r2, r3}
    tst   r7, #2                @ no rotation
    moveq r0, #0
    beq   4f
    mov   r0, #4096
    mov   r1, #0
    mov   r2, #0
    mov   r3, #0
    stmia r12!, {r0, r1, r2, r3}
    stmia r12!, {r0, r1, r2, r3}
    stmia r12!, {r0}
    add   r4, r4, #36
    b     5f
4:  ldmia r4!, {r0, r1, r2, r3, lr}
    stmia r12!, {r0, r1, r2, r3, lr}
    ldmia r4!, {r0, r1, r2, r3}
    stmia r12!, {r0, r1, r2, r3}
5:  tst   r7, #4                @ no translation
    ldmia r4!, {r0, r1, r2}
    movne r0, #0
    movne r1, #0
    movne r2, #0
    stmia r12!, {r0, r1, r2}
    sub   r4, r4, #0x58
    mov   r0, r5
    add   r1, r6, #0x28
    mov   r2, r1
    bl    lerp43
    cmp   r3, #0                @ placed in between?
    bicne r7, r7, #6
    strne r7, [r6]
    movne r0, r6
    moveq r0, r4
    pop   {r1, r4, r5, r6, r7, lr}
    bx    r1
    .ltorg

@ ---- a layer of tiles drawn as 3D (comics, menus): position (+0x34, +0x38, whole pixels), opacity and zoom in between.
@ Four hooks in 0x020382C8, [sp] = its drawer: position (r0 = layer), opacity, translation, zoom; and one to put the position back.
@ While it is drawn, at ST + oJNT: layer, position of this step (x, y), fraction (x, y), opacity, zoom.
layer:
    push  {r4, r5, r6, lr}
    ldr   r6, [sp, #16]
    ldr   r12, =ST
    mov   r4, r0
    add   r5, r12, #oJNT
    ldr   r1, [r4, #0x34]
    ldr   r2, [r4, #0x38]
    ldr   r3, [r6, #0x1C]
    ldr   lr, [r6, #0x2C]
    mov   r0, #0
    stmia r5, {r0, r1, r2}
    str   r0, [r5, #12]
    str   r0, [r5, #16]
    str   r3, [r5, #20]
    str   lr, [r5, #24]
    ldr   r0, [r12, #oK]
    cmp   r0, #0
    beq   1f
    sub   sp, sp, #48           @ as a matrix for lerp43: opacity x 256, zoom; 0x2800 keeps the rows from being taken for rotations
    mov   r0, r3, lsl #8
    str   r0, [sp]
    str   lr, [sp, #12]
    mov   r0, #0x2800
    str   r0, [sp, #4]
    str   r0, [sp, #16]
    mov   r0, #0
    str   r0, [sp, #8]
    str   r0, [sp, #20]
    str   r0, [sp, #24]
    str   r0, [sp, #28]
    str   r0, [sp, #32]
    str   r0, [sp, #44]
    mov   r1, r1, lsl #10
    str   r1, [sp, #36]
    mov   r2, r2, lsl #10
    str   r2, [sp, #40]
    add   r0, r4, #1
    mov   r1, sp
    mov   r2, sp
    bl    lerp43
    cmp   r3, #0
    beq   2f
    ldr   r0, [sp]
    add   r0, r0, #128
    movs  r0, r0, asr #8
    moveq r0, #1
    str   r0, [r5, #20]
    ldr   r0, [sp, #12]
    str   r0, [r5, #24]
    str   r4, [r5]
    ldr   r0, [sp, #36]
    mov   r1, r0, asr #10
    str   r1, [r4, #0x34]
    sub   r0, r0, r1, lsl #10
    mov   r0, r0, lsl #2
    str   r0, [r5, #12]
    ldr   r0, [sp, #40]
    mov   r1, r0, asr #10
    str   r1, [r4, #0x38]
    sub   r0, r0, r1, lsl #10
    mov   r0, r0, lsl #2
    str   r0, [r5, #16]
2:  add   sp, sp, #48
1:  add   r0, r4, #0x34
    pop   {r4, r5, r6, pc}
layera:
    ldr   r0, =ST + oJNT
    ldr   r0, [r0, #20]
    mov   r2, r0, lsl #16
    bx    lr
layert:
    ldr   r2, =ST + oJNT
    ldr   r0, [r2, #12]
    rsb   r0, r0, #0
    str   r0, [sp, #0xB0]
    ldr   r0, [r2, #16]
    rsb   r0, r0, #0
    str   r0, [sp, #0xB4]
    bx    lr
layerz:
    ldr   r0, =ST + oJNT
    ldr   r0, [r0, #24]
    mov   r1, r4
    bx    lr
layerend:
    ldr   r12, =ST + oJNT
    ldmia r12, {r0, r1, r2}
    cmp   r0, #0
    strne r1, [r0, #0x34]
    strne r2, [r0, #0x38]
    mov   r0, #0
    str   r0, [r12]
    add   sp, sp, #0xBC
    pop   {r4, r5, r6, r7, lr}
    bx    lr
    .ltorg

@ ---- texture: called (ARM) at 0x02031648 with the texture matrix ready at sp+8 (its movement at sp+0x38, +0x3C, 0x10000 = a
@ texel), r6 = number of the material, the render state in the r5 kept at sp+0x50. Textures that slide: in between two steps.
texture:
    ldr   r12, =ST
    ldr   r2, [r12, #oK]
    cmp   r2, #0
    moveq r2, #0x12
    bxeq  lr
    push  {r0, r1, r4, r5, r6, r7, r8, lr}      @ sp + 0x20
    ldr   r0, [sp, #0x70]
    ldr   r0, [r0, #4]
    mov   r0, r0, lsl #10
    orr   r0, r6, r0, lsr #4
    orr   r0, r0, #0x60000000
    ldr   r4, [sp, #0x58]
    ldr   r5, [sp, #0x5C]
    mov   r6, r4, asr #4
    mov   r7, r5, asr #4
    sub   sp, sp, #48
    mov   r1, #4096
    mov   r2, #0
    mov   r3, #0
    str   r1, [sp]
    str   r2, [sp, #4]
    str   r2, [sp, #8]
    str   r2, [sp, #12]
    str   r1, [sp, #16]
    str   r2, [sp, #20]
    str   r2, [sp, #24]
    str   r2, [sp, #28]
    str   r1, [sp, #32]
    str   r6, [sp, #36]
    str   r7, [sp, #40]
    str   r2, [sp, #44]
    mov   r1, sp
    mov   r2, sp
    bl    lerp43
    ldr   r1, [r0, #36]
    ldr   r2, [r0, #40]
    sub   r1, r1, r6
    sub   r2, r2, r7
    add   r4, r4, r1, lsl #4
    add   r5, r5, r2, lsl #4
    add   sp, sp, #48
    str   r4, [sp, #0x58]
    str   r5, [sp, #0x5C]
    pop   {r0, r1, r4, r5, r6, r7, r8, lr}
    mov   r2, #0x12
    bx    lr
    .ltorg

@ ---- lerp43: r0 key, r1 matrix of this step (9 + 3 words), r2 where to put the one in between (may be r1).
@ Returns r0 = matrix to use, r3 = 1 if it is in between. In the last quarter keeps the matrix for the next step.
@ Entry: key, step (16 bits), 0, 9 x s16, 0, 3 words.
lerp43:
    push  {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr   r12, =ST
    ldr   r3, =TAB
    ldr   r4, =0x9E3779B1
    ldr   r5, [r12, #oSTEP]
    mul   r6, r0, r4
    mov   r6, r6, lsr #24
    mov   r7, #12               @ probes
    mov   r8, #0                @ free entry
find:
    add   r9, r6, r6, lsl #2
    add   r9, r3, r9, lsl #3
    ldr   r10, [r9]
    cmp   r10, r0
    beq   found
    cmp   r8, #0
    bne   6f
    ldrh  r10, [r9, #4]
    sub   r10, r5, r10
    mov   r10, r10, lsl #16
    cmp   r10, #0x20000         @ not used in this step or the one before
    movhs r8, r9
6:  add   r6, r6, #1
    and   r6, r6, #255
    subs  r7, r7, #1
    bne   find
    movs  r9, r8
    beq   asis                  @ full
    mov   r4, #0
    strh  r4, [r9, #6]
    ldr   r4, [r12, #oK]
    cmp   r4, #4
    beq   keep
    b     asis
found:
    ldr   r4, [r12, #oLIVE]
    cmp   r4, #0
    beq   16f
    mov   r7, r1                @ does it change inside the step? Then it moves by itself: show it where it is
    mov   lr, #12
    mov   r10, #0
15: ldr   r6, [r7], #4
    add   r10, r6, r10, ror #5
    subs  lr, lr, #1
    bne   15b
    eor   r10, r10, r10, lsr #16
    mov   r10, r10, lsl #16
    mov   r10, r10, lsr #16
    ldr   r4, [r12, #oK]
    cmp   r4, #1
    strheq r10, [r9, #0x1A]
    ldrhne r6, [r9, #0x1A]
    cmpne r6, r10
    strhne r5, [r9, #6]
    cmp   r4, #4
    beq   keep
    ldrh  r6, [r9, #6]
    cmp   r6, #0
    bne   asis
16: ldr   r4, [r12, #oK]
    cmp   r4, #4
    beq   keep
    ldrh  r10, [r9, #4]
    add   r10, r10, #1
    eor   r10, r10, r5
    movs  r10, r10, lsl #16
    bne   asis                  @ not drawn in the step before
    @ far away or turned more than 90 degrees: not the same movement
    add   r3, r9, #0x1C
    add   r7, r1, #36
    ldr   r11, =0x10000
    mov   lr, #3
7:  ldr   r6, [r3], #4
    ldr   r8, [r7], #4
    subs  r6, r6, r8
    rsbmi r6, r6, #0
    cmp   r6, r11
    bhi   asis
    subs  lr, lr, #1
    bne   7b
    add   r3, r9, #8
    mov   r7, r1
    mov   lr, #3
8:  ldrsh r6, [r3], #2
    ldr   r8, [r7], #4
    mul   r10, r6, r8
    ldrsh r6, [r3], #2
    ldr   r8, [r7], #4
    mla   r10, r6, r8, r10
    ldrsh r6, [r3], #2
    ldr   r8, [r7], #4
    mlas  r10, r6, r8, r10
    bmi   asis
    subs  lr, lr, #1
    bne   8b
    @ rotation, row by row
    str   r2, [r12, #0x14]
    add   r3, r9, #8
    mov   lr, #3
9:  ldmia r1!, {r6, r7, r8}
    mul   r10, r6, r6           @ is it a pure rotation?
    mla   r10, r7, r7, r10
    mla   r10, r8, r8, r10
    sub   r10, r10, #0x1000000
    add   r10, r10, #0x40000
    str   r10, [r12, #0x18]
    ldrsh r10, [r3], #2
    ldrsh r11, [r3], #2
    ldrsh r0, [r3], #2
    sub   r6, r6, r10
    mul   r6, r4, r6
    add   r6, r10, r6, asr #2
    sub   r7, r7, r11
    mul   r7, r4, r7
    add   r7, r11, r7, asr #2
    sub   r8, r8, r0
    mul   r8, r4, r8
    add   r8, r0, r8, asr #2
    ldr   r10, [r12, #0x18]
    cmp   r10, #0x80000
    bhs   10f
    mul   r10, r6, r6           @ back to length 1: q * (3 - |q|^2) / 2
    mla   r10, r7, r7, r10
    mla   r10, r8, r8, r10
    mov   r10, r10, lsr #12
    rsb   r10, r10, #0x3000
    mul   r6, r10, r6
    mul   r7, r10, r7
    mul   r8, r10, r8
    mov   r6, r6, asr #13
    mov   r7, r7, asr #13
    mov   r8, r8, asr #13
10: stmia r2!, {r6, r7, r8}
    subs  lr, lr, #1
    bne   9b
    add   r3, r9, #0x1C
    mov   lr, #3
11: ldr   r6, [r1], #4
    ldr   r7, [r3], #4
    sub   r6, r6, r7
    mul   r6, r4, r6
    add   r6, r7, r6, asr #2
    str   r6, [r2], #4
    subs  lr, lr, #1
    bne   11b
    ldr   r0, [r12, #0x14]
    mov   r3, #1
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, pc}
keep:
    str   r0, [r9]
    strh  r5, [r9, #4]
    add   r3, r9, #8
    mov   lr, #9
    mov   r7, r1
12: ldr   r6, [r7], #4
    strh  r6, [r3], #2
    mov   r8, r6, lsl #16
    cmp   r6, r8, asr #16       @ does not fit (scale of 8 or more): do not use it
    strhne r8, [r9, #4]
    subs  lr, lr, #1
    bne   12b
    add   r3, r3, #2
    ldmia r7, {r6, r8, r10}
    stmia r3, {r6, r8, r10}
asis:
    mov   r0, r1
    mov   r3, #0
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, pc}
    .ltorg
