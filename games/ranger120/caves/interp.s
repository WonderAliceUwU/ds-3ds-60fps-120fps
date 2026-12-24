@ What is drawn half way between two steps. PASS: 0 = nothing to do, 1 = the picture in between, 2 = the real one.
@
@ In the real picture every draw keeps what it used (a record of 9 words). In the picture in between it looks its
@ record of the step before up and draws with the average. The game's objects get their values back at once, so
@ the logic never sees the averages.
@ Records: who, x, y, z, scale x, scale y, angle or scale z, two offsets.

@ r0 = who. Returns r1 = its record of the step before (Z clear) or none (Z set). An object drawn several times
@ (after-images) gets its records in order. The search starts after the last one found: the order hardly changes.
FIND:
    push  {r4, r5, lr}
    ldr   r5, =DATA
    ldr   r2, [r5, #NOLD]
    ldr   r3, [r5, #CUR]
    ldr   r4, =LIST
    mov   r12, r2
1:  subs  r12, r12, #1
    movmi r1, #0
    bmi   2f
    cmp   r3, r2
    movhs r3, #0
    add   r1, r3, r3, lsl #3
    add   r1, r4, r1, lsl #2
    add   r3, r3, #1
    ldr   lr, [r1]
    cmp   lr, r0
    bne   1b
    mov   lr, #0                  @ used
    str   lr, [r1]
    str   r3, [r5, #CUR]
2:  cmp   r1, #0
    pop   {r4, r5, pc}

@ Returns r1 = a free record, or none (Z set).
NEW:
    ldr   r3, =DATA
    ldr   r2, [r3, #NNEW]
    cmp   r2, #RECMAX
    movhs r1, #0
    bhs   1f
    add   r1, r2, #1
    str   r1, [r3, #NNEW]
    ldr   r1, =LIST
    add   r2, r2, r2, lsl #3
    add   r1, r1, r2, lsl #2
1:  cmp   r1, #0
    bx    lr

@ r5-r7 = position now, r1 = record: r5-r7 = half way. Z clear if it is a jump. 0x200 is a pixel; between two
@ whole pixels the result is a whole pixel too, the lower one, like the camera's: what the camera follows would
@ otherwise shake against the scenery.
HALFPOS:
    push  {r8, lr}
    ldmib r1, {r2, r3, r12}
    mov   lr, #CUT
    sub   r8, r5, r2
    add   r8, r8, lr
    cmp   r8, lr, lsl #1
    subls r8, r6, r3
    addls r8, r8, lr
    cmpls r8, lr, lsl #1
    subls r8, r7, r12
    addls r8, r8, lr
    cmpls r8, lr, lsl #1
    bhi   1f
    orr   r8, r5, r2
    add   r5, r5, r2
    mov   r5, r5, asr #1
    movs  r8, r8, lsl #23
    biceq r5, r5, #0x100
    orr   r8, r6, r3
    add   r6, r6, r3
    mov   r6, r6, asr #1
    movs  r8, r8, lsl #23
    biceq r6, r6, #0x100
    orr   r8, r7, r12
    add   r7, r7, r12
    mov   r7, r7, asr #1
    movs  r8, r8, lsl #23
    biceq r7, r7, #0x100
    cmp   r0, r0
    pop   {r8, pc}
1:  movs  r8, #1
    pop   {r8, pc}

@ r2 = now, r3 = before: r2 = half way, unless the sign changes (mirrored) or it was over 4 times as big: things
@ that open, such as the band at the start of a capture, have their whole size the step before they show.
HALFSCALE:
    eors  r12, r2, r3
    bxmi  lr
    cmp   r2, #0
    bmi   1f
    cmp   r3, r2, lsl #2
    bxgt  lr
    b     2f
1:  cmp   r3, r2, lsl #2
    bxlt  lr
2:  add   r2, r2, r3
    mov   r2, r2, asr #1
    bx    lr

@ OBJ: hook at 0x01FF838C (ITCM), draws a sprite: characters, Pokemon, effects, the stylus. r0 = the object.
OBJ:
    ldr   r12, =DATA
    ldr   r12, [r12, #PASS]
    cmp   r12, #0
    beq   OBJ0
    push  {r0-r11, lr}
    mov   r4, r0
    cmp   r12, #2
    beq   objkeep
    ldr   r12, =DATA
    ldr   r12, [r12, #NOMIX]
    cmp   r12, #0
    bne   objplain
    bl    FIND
    beq   objplain
    add   r5, r4, #0x4C
    ldmia r5, {r5-r7}
    bl    HALFPOS
    bne   objplain
    ldr   r8, [r4, #0x4C]
    ldr   r9, [r4, #0x50]
    ldr   r10, [r4, #0x54]
    ldr   r11, [r4, #0x70]
    push  {r8-r11}
    ldr   r8, [r4, #0x74]
    ldrh  r9, [r4, #0x80]
    add   r12, r4, #0x200
    ldrh  r10, [r12, #0xAA]
    ldrh  r11, [r12, #0xAC]
    push  {r8-r11}
    add   r12, r4, #0x4C
    stmia r12, {r5-r7}
    ldr   r2, [r4, #0x70]
    ldr   r3, [r1, #16]
    bl    HALFSCALE
    str   r2, [r4, #0x70]
    mov   r2, r8
    ldr   r3, [r1, #20]
    bl    HALFSCALE
    str   r2, [r4, #0x74]
    ldr   r3, [r1, #24]
    sub   r2, r9, r3              @ the short way round
    mov   r2, r2, lsl #16
    add   r3, r3, r2, asr #17
    strh  r3, [r4, #0x80]
    add   r12, r4, #0x200
    ldrsh r2, [r12, #0xAA]
    ldr   r3, [r1, #28]
    add   r2, r2, r3
    mov   r2, r2, asr #1
    strh  r2, [r12, #0xAA]
    ldrsh r2, [r12, #0xAC]
    ldr   r3, [r1, #32]
    add   r2, r2, r3
    mov   r2, r2, asr #1
    strh  r2, [r12, #0xAC]
    add   r12, sp, #32
    ldmia r12, {r0-r3}
    bl    OBJ0
    pop   {r8-r11}
    str   r8, [r4, #0x74]
    strh  r9, [r4, #0x80]
    add   r12, r4, #0x200
    strh  r10, [r12, #0xAA]
    strh  r11, [r12, #0xAC]
    pop   {r8-r11}
    str   r8, [r4, #0x4C]
    str   r9, [r4, #0x50]
    str   r10, [r4, #0x54]
    str   r11, [r4, #0x70]
    add   sp, sp, #4
    pop   {r1-r11, pc}
objkeep:
    bl    NEW
    beq   objplain
    add   r5, r4, #0x4C
    ldmia r5, {r5-r7}
    ldr   r8, [r4, #0x70]
    ldr   r9, [r4, #0x74]
    ldrh  r10, [r4, #0x80]
    stmia r1!, {r4-r10}
    add   r12, r4, #0x200
    ldrsh r5, [r12, #0xAA]
    ldrsh r6, [r12, #0xAC]
    stmia r1, {r5, r6}
objplain:
    pop   {r0-r11, lr}
OBJ0:
    push  {r4-r11, lr}
    ldr   pc, =0x01FF8390

@ BILL: hook at 0x01FFEF2C (ITCM), draws shadows and flat pictures. r0 = the object.
BILL:
    ldr   r12, =DATA
    ldr   r12, [r12, #PASS]
    cmp   r12, #0
    beq   BILL0
    push  {r0-r11, lr}
    mov   r4, r0
    cmp   r12, #2
    beq   billkeep
    ldr   r12, =DATA
    ldr   r12, [r12, #NOMIX]
    cmp   r12, #0
    bne   billplain
    bl    FIND
    beq   billplain
    ldmib r4, {r5-r7}
    bl    HALFPOS
    bne   billplain
    ldmib r4, {r8-r11}
    push  {r8-r11}
    ldr   r8, [r4, #0x14]
    ldr   r9, [r4, #0x18]
    push  {r8, r9}
    stmib r4, {r5-r7}
    mov   r2, r11
    ldr   r3, [r1, #16]
    bl    HALFSCALE
    str   r2, [r4, #0x10]
    mov   r2, r8
    ldr   r3, [r1, #20]
    bl    HALFSCALE
    str   r2, [r4, #0x14]
    mov   r2, r9
    ldr   r3, [r1, #24]
    bl    HALFSCALE
    str   r2, [r4, #0x18]
    add   r12, sp, #24
    ldmia r12, {r0-r3}
    bl    BILL0
    pop   {r8, r9}
    str   r8, [r4, #0x14]
    str   r9, [r4, #0x18]
    pop   {r8-r11}
    stmib r4, {r8-r11}
    add   sp, sp, #4
    pop   {r1-r11, pc}
billkeep:
    bl    NEW
    beq   billplain
    ldmib r4, {r5-r10}
    stmia r1, {r4-r10}
billplain:
    pop   {r0-r11, lr}
BILL0:
    push  {r4-r10, lr}
    ldr   pc, =0x01FFEF30

@ LINE: hook at 0x020218AC, draws a run of the capture line. r0 = the line object, r1 = points (24 bytes: -, two
@ edges x y x y, length), r2 = segments, r3 = colour, [sp] = whether its glow moves on.
@ The line being drawn is at +0x400 and grows by one point a step: in between, its last point is drawn half way to
@ the one before. Loops are counted from other data, and the point gets its place back at once.
LINE:
    ldr   r12, =DATA
    ldr   r12, [r12, #PASS]
    cmp   r12, #0
    beq   LINE0
    push  {r4-r11, lr}
    ldr   r12, [sp, #36]
    push  {r3, r12}               @ the colour and the argument in the stack, for the game's function
    ldr   r5, =DATA
    mov   r4, r0
    mov   r6, r1
    add   r7, r2, r2, lsl #1
    add   r7, r1, r7, lsl #3      @ the last point
    mov   r8, #0
    add   r9, r0, #0xE200
    ldr   r9, [r9, #0xB4]         @ the glow
    cmp   r2, #2
    blt   lineplain
    add   r12, r0, #0x400
    cmp   r12, r1
    bne   LOOPS
    ldr   r12, [r5, #PASS]
    cmp   r12, #2
    beq   linekeep
    ldr   r12, [r5, #LINEOK]
    cmp   r12, #0
    beq   lineplain
    ldr   r12, [r5, #NOMIX]
    cmp   r12, #0
    bne   lineplain
    ldr   r10, [r7, #4 - 24]      @ is the point before the last one where the line ended a step ago?
    ldr   r12, [r7, #12 - 24]
    add   r10, r10, r12
    ldr   r12, [r5, #LINEX]
    sub   r10, r10, r12
    add   r10, r10, #0x4000
    cmp   r10, #0x8000
    bhs   lineplain
    ldr   r10, [r7, #8 - 24]
    ldr   r12, [r7, #16 - 24]
    add   r10, r10, r12
    ldr   r12, [r5, #LINEY]
    sub   r10, r10, r12
    add   r10, r10, #0x4000
    cmp   r10, #0x8000
    bhs   lineplain
    mov   r8, #1
    push  {r0-r3}
    ldmib r7, {r0-r3, r12}
    add   r10, r5, #LINESAVE
    stmia r10, {r0-r3, r12}
    mov   r12, r12, asr #1
    str   r12, [r7, #20]
    mov   r11, #4
1:  ldr   r0, [r7, r11]
    sub   r12, r11, #24
    ldr   r1, [r7, r12]
    add   r0, r0, r1
    mov   r0, r0, asr #1
    str   r0, [r7, r11]
    add   r11, r11, #4
    cmp   r11, #20
    blo   1b
    pop   {r0-r3}
    b     lineplain
linekeep:
    ldr   r10, [r7, #4]
    ldr   r12, [r7, #12]
    add   r10, r10, r12
    str   r10, [r5, #LINEX]
    ldr   r10, [r7, #8]
    ldr   r12, [r7, #16]
    add   r10, r10, r12
    str   r10, [r5, #LINEY]
    mov   r12, #1
    str   r12, [r5, #LINEOK]
lineplain:
    pop   {r3, r12}
    push  {r3, r12}
    str   r12, [sp]
    bl    LINE0
    add   sp, sp, #8
    ldr   r12, [r5, #PASS]
    cmp   r12, #1
    popne {r4-r11, pc}
    add   r4, r4, #0xE200         @ the glow moves once a step, in the real picture
    ldr   r12, [r4, #0xB4]
    cmp   r12, r9
    strne r4, [r5, #GLOWAT]       @ if there is no time for that one, FRAME moves it
    strne r12, [r5, #GLOWNEW]
    str   r9, [r4, #0xB4]
    cmp   r8, #0
    popeq {r4-r11, pc}
    cmp   r8, #2
    beq   LOOPBACK
    add   r10, r5, #LINESAVE
    ldmia r10, {r0-r3, r12}
    stmib r7, {r0-r3, r12}
    pop   {r4-r11, pc}
LINE0:
    push  {r4-r11, lr}
    ldr   pc, =0x020218B0

@ LOOPS: a finished loop. It widens, narrows and fades: five at +0x1014, 0xC00 apart, with segments, state, width and
@ colour at +0x4C14, 20 apart. In between: the average width, around the same middle, and the average colour, if they
@ were near. RINGOLD = width and colour of the last step.
@ r4 = the line object, r5 = DATA, r6 = first point, r7 = last one; r0-r3 stay. r8 = 2: the points have to be put back.
LOOPS:
    push  {r0-r3}
    add   r10, r4, #0x4C00
    add   r10, r10, #0x14
    add   r11, r4, #0x1000
    add   r11, r11, #0x14
    ldr   r12, =RINGOLD
1:  cmp   r11, r6
    bhi   9f
    addlo r11, r11, #0xC00
    addlo r10, r10, #20
    addlo r12, r12, #8
    blo   1b
    ldr   r0, [r10, #8]           @ width
    ldr   r1, [r10, #12]          @ colour
    ldr   r2, [r5, #PASS]
    cmp   r2, #2
    stmiaeq r12, {r0, r1}
    beq   9f
    ldr   r2, [r10, #4]
    cmp   r2, #0                  @ new
    beq   9f
    ldmia r12, {r11, r12}
    sub   r12, r12, r1            @ the colour goes down by 3 of 31
    sub   r3, r12, #1
    cmp   r3, #0x30000
    bhs   2f
    add   r3, r1, r12, asr #1
    mov   r3, r3, lsr #16
    orr   r3, r3, r3, lsl #5
    orr   r3, r3, r3, lsl #5
    ldr   r12, =0x04000480
    str   r3, [r12]
2:  subs  r3, r11, r0
    beq   9f
    add   r12, r3, #0x2000
    cmp   r12, #0x4000
    bhi   9f
    add   r11, r0, r3, asr #1
    mov   r1, r0
    mov   r0, r11, lsl #12
    ldr   r12, =0x020D8BD4        @ r0 / r1
    blx   r12
    mov   r10, r0                 @ half way width / width, 12 bits
    bl    LOOPROOM
    sub   r0, r7, r6
    add   r0, r0, r11
    ldr   r1, =SKIPS - 24
    cmp   r0, r1
    bhi   9f                      @ no room for the points: as it is
    mov   r8, #2
    mov   lr, r6
3:  ldmib lr, {r0-r3}             @ the two edges: x, y, x, y
    stmia r11!, {r0-r3}
    add   r12, r0, r2
    sub   r0, r0, r2
    mul   r2, r0, r10
    mov   r2, r2, asr #13
    add   r0, r2, r12, asr #1
    rsb   r2, r2, r12, asr #1
    add   r12, r1, r3
    sub   r1, r1, r3
    mul   r3, r1, r10
    mov   r3, r3, asr #13
    add   r1, r3, r12, asr #1
    rsb   r3, r3, r12, asr #1
    stmib lr, {r0-r3}
    add   lr, lr, #24
    cmp   lr, r7
    bls   3b
9:  pop   {r0-r3}
    b     lineplain
LOOPBACK:
    bl    LOOPROOM
1:  ldmia r11!, {r0-r3}
    stmib r6, {r0-r3}
    add   r6, r6, #24
    cmp   r6, r7
    bls   1b
    pop   {r4-r11, pc}
LOOPROOM:                         @ r11 = what the records of the last step leave free in LIST
    ldr   r3, [r5, #NOLD]
    ldr   r11, =LIST
    add   r3, r3, r3, lsl #3
    add   r11, r11, r3, lsl #2
    bx    lr

@ BGANIM: hook at 0x02055D08, moves the animated tiles on: once a step, in the real picture.
@ The picture in between only notes the call down (SKIPS: r0-r2, r5 = the background, r8 = 1); doing it there would
@ change the tiles while the real picture before it is on the screen. It answers 0: nothing changed.
BGANIM:
    push  {r3, r4}
    ldr   r12, =DATA
    ldr   r3, [r12, #PASS]
    cmp   r3, #1
    popne {r3, r4}
    bne   BGANIM0
    ldr   r3, [r12, #NSKIP]
    cmp   r3, #SKIPMAX
    addlo r4, r3, #1
    strlo r4, [r12, #NSKIP]
    ldrlo r4, =SKIPS
    addlo r3, r3, r3, lsl #2
    addlo r4, r4, r3, lsl #2
    stmlo r4, {r0, r1, r2, r5, r8}
    pop   {r3, r4}
    mov   r0, #0
    bx    lr
BGANIM0:
    push  {r4-r11, lr}
    ldr   pc, =0x02055D0C

@ The calls noted down, when the picture in between took the place of the real one. After each, the same as the
@ caller does (0x01FFBA7C).
BGLATE:
    push  {r4-r8, lr}
    ldr   r7, =DATA
    ldr   r7, [r7, #NSKIP]
    ldr   r4, =SKIPS
1:  subs  r7, r7, #1
    popmi {r4-r8, pc}
    ldmia r4!, {r0, r1, r2, r5, r8}
    bl    BGANIM0
    mov   r6, r0
    tst   r6, #1
    beq   2f
    mov   r0, r5
    ldr   r12, =0x020541E0
    blx   r12
    strb  r8, [r5, #0x42]
2:  tst   r6, #2
    strneb r8, [r5, #0x43]
    b     1b

@ ADVANCE: hook at 0x01FF8B04 (ITCM), moves a sprite's animation on. The logic does it for most sprites, but some
@ (the picture that opens a capture) do it when they are drawn: once a step, in the first of its two pictures.
ADVANCE:
    ldr   r12, =DATA
    ldr   r12, [r12, #HALFDONE]
    cmp   r12, #0
    bxne  lr
    push  {r4, r5, lr}
    ldr   pc, =0x01FF8B08

@ The camera: position (3 words) and shake (3 words). r4 = the game. Returns r0 = the camera or none (Z set).
CAMERA:
    ldr   r0, [r4, #0x130]
    add   r0, r0, #0x7800
    ldr   r0, [r0, #0x28]         @ scene + 0x910 + 0x6F18
    cmp   r0, #0
    bx    lr

CAMKEEP:
    push  {r4-r10, lr}
    ldr   r5, =DATA
    mov   r1, #0
    str   r1, [r5, #CAMOK]
    bl    CAMERA
    popeq {r4-r10, pc}
    str   r0, [r5, #CAMOK]
    add   r1, r5, #CAMOLD
    add   r2, r0, #0x64
    ldmia r2, {r6-r8}
    stmia r1!, {r6-r8}
    add   r2, r0, #0x7C
    ldmia r2, {r6-r8}
    stmia r1, {r6-r8}
    pop   {r4-r10, pc}

@ Puts the camera half way. A camera that jumps is a cut: nothing is mixed (NOMIX).
CAMHALF:
    push  {r4-r10, lr}
    ldr   r5, =DATA
    mov   r1, #1
    str   r1, [r5, #NOMIX]
    mov   r1, #0
    str   r1, [r5, #CAMSET]
    bl    CAMERA
    popeq {r4-r10, pc}
    ldr   r1, [r5, #CAMOK]
    cmp   r0, r1
    popne {r4-r10, pc}
    add   r1, r5, #CAMOLD
    add   r2, r5, #CAMSAVE
    add   r3, r0, #0x64
    mov   r6, #6
1:  ldr   r7, [r3]
    ldr   r8, [r1], #4
    str   r7, [r2], #4
    sub   r9, r7, r8
    add   r9, r9, #CAMCUT
    cmp   r9, #CAMCUT * 2
    pophi {r4-r10, pc}
    add   r7, r7, r8
    mov   r7, r7, asr #1
    str   r7, [r2, #20]           @ CAMSAVE + 24: the averages
    add   r3, r3, #4
    cmp   r6, #4
    addeq r3, r3, #0x7C - 0x70
    subs  r6, r6, #1
    bne   1b
    str   r6, [r5, #NOMIX]
    str   r0, [r5, #CAMSET]
    add   r1, r5, #CAMSAVE + 24
    b     CAMPUT
CAMBACK:
    push  {r4-r10, lr}
    ldr   r5, =DATA
    ldr   r0, [r5, #CAMSET]
    cmp   r0, #0
    popeq {r4-r10, pc}
    add   r1, r5, #CAMSAVE
CAMPUT:
    ldmia r1, {r2, r3, r6, r7, r8, r9}
    add   r1, r0, #0x64
    stmia r1, {r2, r3, r6}
    add   r1, r0, #0x7C
    stmia r1, {r7, r8, r9}
    pop   {r4-r10, pc}
    .ltorg
