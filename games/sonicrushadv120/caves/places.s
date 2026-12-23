@ Backgrounds, sprites and the water line half way between two steps.
@
@ A sprite is matched with the previous step by its animator (the game's object that draws it). The picture in
@ between is the current one moved back half of what each sprite and background moved, always rounded the same
@ way: a sprite that stands still in the level moves exactly like the background.
@
@ Table of a step and engine: +0 how many, +4 records of 16 bytes: animator, x | y << 16, first entry of the
@ game's sprite pool | WORLD if it is placed with the camera, how far it moved in the level (or on the screen).

.equ WORLD, 0x10000

@ Start of a step: the tables of the last one become the previous ones.
SPR_NEW:
    ldr   r0, [r4, #PAR]
    eor   r0, r0, #1
    str   r0, [r4, #PAR]
    ldr   r1, =SPRTAB
    add   r2, r1, r0, lsl #13      @ this step: two tables of 0x1000
    eor   r0, r0, #1
    add   r1, r1, r0, lsl #13
    str   r2, [r4, #SPRCUR]
    str   r1, [r4, #SPRPREV]
    mov   r0, #0
    str   r0, [r2]
    add   r2, r2, #0x1000
    str   r0, [r2]
    bx    lr

@ Entries of the game's functions that draw a sprite (r0 = animator: engine +4, x +8, y +10). The last two draw on
@ both screens (x, y of engine A at +0x68, of B at +0x6C), some times through the first two.
.macro DRAW name, back, rec
\name:
    ldr   r12, =DATA
    ldr   r12, [r12, #REC]
    cmp   r12, #0
    beq   1f
    push  {r0-r5, lr}
    bl    \rec
    pop   {r0-r5, lr}
1:  push  {r3-r11, lr}
    ldr   r12, =\back
    bx    r12
.endm
    DRAW DRAW_A, 0x02080680, REC1
    DRAW DRAW_B, 0x02080B60, REC1
    DRAW DRAW_C, 0x020815D4, REC2
    DRAW DRAW_D, 0x02081D38, REC2

REC1:
    ldr   r5, [sp, #24]            @ who draws
    ldr   r12, =0x020815D0
    sub   r12, r5, r12
    ldr   r3, =0x1200
    cmp   r12, r3
    bxcc  lr                       @ already written down
    ldr   r1, [r0, #4]
    ldr   r3, [r0, #8]             @ x | y << 16
    mov   r4, #0
    ldr   r12, =0x02007C00         @ rings
    sub   r12, r5, r12
    cmp   r12, #0x300
    movcc r4, #WORLD
    ldr   r12, =0x0200E070         @ the water's surface
    cmp   r5, r12
    moveq r4, #WORLD
    b     ADDREC
REC2:
    push  {r6, lr}
    ldr   r5, [sp, #32]
    mov   r4, #0
    ldr   r12, =0x020720C8         @ drawn by an object: placed with the camera unless its flag 0x80 (r11) is set
    cmp   r5, r12
    ldrne r12, =0x020720BC
    cmpne r5, r12
    bne   1f
    cmp   r11, #0
    moveq r4, #WORLD
1:  mov   r6, r4
    mov   r1, #0
    ldr   r3, [r0, #0x68]
    bl    ADDREC
    mov   r4, r6
    mov   r1, #1
    ldr   r3, [r0, #0x6C]
    bl    ADDREC
    pop   {r6, pc}
ADDREC:                            @ r0 = animator, r1 = engine, r3 = place, r4 = flags
    ldr   r12, =DATA
    ldr   r12, [r12, #SPRCUR]
    add   r12, r12, r1, lsl #12
    ldr   r2, =POOLS
    ldr   r2, [r2, r1, lsl #2]
    ldrh  r2, [r2]
    orr   r4, r4, r2
    ldr   r2, [r12]
    cmp   r2, #MAXSPR
    bxcs  lr
    add   r1, r2, #1
    str   r1, [r12], #4
    add   r12, r12, r2, lsl #4
    mov   r1, #0
    stmia r12, {r0, r3, r4}
    str   r1, [r12, #12]
    bx    lr

@ ENTRY: entry of 0x0207D578 (new entry in the sprite pool; r0 = engine). Who asks for one directly gets a record
@ without animator, which does not move.
ENTRY:
    ldr   r12, =DATA
    ldr   r12, [r12, #REC]
    cmp   r12, #0
    beq   1f
    ldr   r12, =0x0208067C
    sub   r12, lr, r12
    ldr   r2, =0x2200
    cmp   r12, r2
    bcc   1f
    push  {r0-r4, lr}
    mov   r1, r0
    mov   r0, #0
    mov   r3, #0
    mov   r4, #0
    bl    ADDREC
    pop   {r0-r4, lr}
1:  ldr   r2, =POOLS               @ the instruction replaced
    ldr   r12, =0x0207D57C
    bx    r12

@ OAM: sites 0x02079634 and 0x0207963C, were `bl 0x0207D730` (r0 = engine: sprite pool to OAM order).
@ Before it: how much each OAM entry has to move back. SLOTS + 0x204 * engine: how many, x/2 | y/2 << 16 of each.
OAM:
    ldr   r12, =DATA
    ldr   r1, [r12, #REC]
    cmp   r1, #0
    beq   oam_game
    push  {r0, r4-r11, lr}
    mov   r4, r12
    mov   r5, r0
    cmp   r0, #0
    bleq  CAMERAS
    add   r11, r4, #CAMD
    add   r11, r11, r5, lsl #3
    ldmia r11, {r10, r11}          @ how far the camera moved: x, y
    ldr   r6, =POOLS
    ldr   r6, [r6, r5, lsl #2]
    ldrh  r7, [r6]                 @ entries in the pool
    mov   r0, r7
    ldr   r1, =ENTRYMOVE
    mov   r2, #0
1:  subs  r0, r0, #1               @ nothing moves by default
    strpl r2, [r1, r0, lsl #2]
    bpl   1b
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    beq   order
    ldr   r8, [r4, #SPRCUR]
    add   r8, r8, r5, lsl #12
    ldr   r9, [r8], #4
record:
    subs  r9, r9, #1
    bmi   order
    ldmia r8, {r0, r2, r3}         @ animator, place, first entry
    add   r8, r8, #16
    cmp   r9, #0
    ldrne r12, [r8, #8]
    moveq r12, r7
    bic   r12, r12, #WORLD         @ end of its entries
    bic   r1, r3, #WORLD
    cmp   r0, #0
    cmpne r1, r12
    beq   record
    push  {r1, r12}
    bl    MATCH
    ldr   r1, [r4, #MOVED]
    str   r1, [r8, #-4]
    pop   {r1, r12}
    ldr   r2, =ENTRYMOVE
2:  str   r0, [r2, r1, lsl #2]
    add   r1, r1, #1
    cmp   r1, r12
    bcc   2b
    b     record
order:
    ldr   r8, =SLOTS
    add   r8, r8, r5, lsl #9
    add   r8, r8, r5, lsl #2
    add   r9, r8, #4
    mov   r0, #0                   @ list
    ldr   r1, =0xC08
    add   r1, r6, r1               @ heads
    ldr   r2, =0x80E
    add   r2, r6, r2               @ "next" of the entries
    ldr   r3, =ENTRYMOVE
    ldr   r7, =0xFFFF
3:  ldrh  r12, [r1], #2
4:  cmp   r12, r7
    beq   5f
    ldr   r11, [r3, r12, lsl #2]
    str   r11, [r9], #4
    lsl   r12, r12, #3
    ldrh  r12, [r2, r12]
    b     4b
5:  add   r0, r0, #1
    cmp   r0, #32
    bne   3b
    sub   r9, r9, r8
    sub   r9, r9, #4
    lsr   r9, r9, #2
    str   r9, [r8]
    pop   {r0, r4-r11, lr}
oam_game:
    ldr   r12, =0x0207D730
    bx    r12

@ GROUND: site 0x02009BE4, was `bl 0x0200895C`. The ground (backgrounds 2 and 3): its scroll is only the place inside a
@ tile, the rest is which part of the level is put in a map in main RAM and copied to VRAM. The function that does all
@ that only reads the camera, so it is called later: with the camera half way for the picture in between, then with the
@ real one. Here the camera is kept as it is now: the game clears part of it afterwards.
GROUND:
    ldr   r12, =DATA
    ldr   r0, [r12, #REC]
    cmp   r0, #0
    ldreq r12, =0x0200895C
    bxeq  r12
    mov   r0, #1
    str   r0, [r12, #GROUNDON]
    ldr   r0, =CAM
    ldr   r1, =CAMPRE
    mov   r2, #0xE0
    b     COPY

@ The same maps as when the camera was kept? (the act may have ended in this step). Changes r0-r3.
GROUNDOK:
    ldr   r0, [r4, #GROUNDON]
    cmp   r0, #0
    bxeq  lr
    ldr   r1, =CAM
    ldr   r2, =CAMPRE
    ldr   r0, [r1, #0x30]
    ldr   r3, [r2, #0x30]
    cmp   r0, r3
    ldreq r0, [r1, #0xA0]
    ldreq r3, [r2, #0xA0]
    cmpeq r0, r3
    movne r0, #0
    strne r0, [r4, #GROUNDON]
    bx    lr

@ With the camera of this step. Its fields end as the game left them.
GROUNDREAL:
    push  {lr}
    ldr   r0, [r4, #GROUNDON]
    cmp   r0, #0
    popeq {pc}
    ldr   r0, =CAM
    ldr   r1, =CAMPOST
    mov   r2, #0xE0
    bl    COPY
GROUNDAGAIN:                       @ (CAMPOST is already there)
    ldr   r0, =CAMPRE
    ldr   r1, =CAM
    mov   r2, #0xE0
    bl    COPY
    ldr   r12, =0x0200895C
    blx   r12
    ldr   r0, =CAMPOST
    ldr   r1, =CAM
    mov   r2, #0xE0
    bl    COPY
    pop   {pc}

@ Half way. The camera stays there for the VBlank work, which looks for the water's line with it.
GROUNDHALF:
    push  {r5-r9, lr}
    ldr   r0, =CAM
    ldr   r1, =CAMPOST
    mov   r2, #0xE0
    bl    COPY
    ldr   r0, =CAMPRE
    ldr   r1, =CAM
    mov   r2, #0xE0
    bl    COPY
    bl    GPLACES
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    ldrne r0, [r4, #OLDGROUND]
    cmpne r0, #0
    beq   3f
    ldr   r5, =GP                  @ + 0x20 * engine: x, y, water line; +0x10 those of the last step
    ldr   r6, =CAM
    mov   r9, #2
1:  mov   r7, #0
2:  add   r0, r5, r7
    ldr   r1, [r0]
    ldr   r2, [r0, #0x10]
    sub   r2, r1, r2
    add   r3, r2, #64
    cmp   r3, #128
    movhi r2, #-1
    add   r2, r2, #1
    subs  r2, r1, r2, asr #1
    movmi r2, r1
    cmp   r7, #8
    addcc r0, r6, r7
    lslcc r2, r2, #12
    strcc r2, [r0, #4]
    strcsh r2, [r6, #0x6E]
    add   r7, r7, #4
    cmp   r7, #12
    bne   2b
    mov   r0, #0
    str   r0, [r6, #0x1C]          @ the shake is in the place already
    add   r5, r5, #0x20
    add   r6, r6, #0x70
    subs  r9, r9, #1
    bne   1b
3:  ldr   r12, =0x0200895C
    blx   r12
    pop   {r5-r9, pc}

@ Where the ground is shown, in pixels, into GP. Engine B forgets the shake for the place inside a tile: so here.
GPLACES:
    push  {r5-r7, lr}
    ldr   r5, =CAMPRE
    ldr   r6, =GP
    mov   r7, #0
1:  add   r12, r5, r7
    ldr   r0, [r12, #4]
    ldrsh r1, [r12, #0x1C]
    asr   r0, r0, #12
    add   r2, r0, r1
    str   r2, [r6]
    ldr   r1, [r12, #8]
    ldrsh r3, [r12, #0x1E]
    asr   r1, r1, #12
    add   r3, r1, r3
    str   r3, [r6, #4]
    cmp   r7, #0
    beq   2f
    bic   r2, r2, #7
    and   r0, r0, #7
    orr   r2, r2, r0
    bic   r3, r3, #7
    and   r1, r1, #7
    orr   r3, r3, r1
    stmia r6, {r2, r3}
2:  ldrh  r0, [r12, #0x6E]
    str   r0, [r6, #8]
    add   r6, r6, #0x20
    add   r7, r7, #0x70
    cmp   r7, #0xE0
    bne   1b
    pop   {r5-r7, pc}

@ How far a sprite moved. r0 = animator, r2 = place, r3 & WORLD, r5 = engine, r10, r11 = camera's move.
@ Returns x/2 | y/2 << 16. Several sprites can share an animator (rings, the parts of the boost gauge, digits): the
@ one whose place fits best, counting that the camera moved if it is placed with it. If none is near, or it is
@ new, it moved as the level did (with the camera) or did not move (the others).
MATCH:
    push  {r4-r11, lr}
    tst   r3, #WORLD
    moveq r10, #0
    moveq r11, #0
    lsl   r6, r2, #16
    asr   r6, r6, #16              @ x
    asr   r7, r2, #16              @ y
    ldr   r1, [r4, #SPRPREV]
    add   r1, r1, r5, lsl #12
    ldr   r2, [r1], #4
    mov   r8, #0                   @ found
    mvn   r9, #0x80000000          @ best distance
1:  subs  r2, r2, #1
    bmi   3f
    ldr   r12, [r1], #16
    cmp   r12, r0
    bne   1b
    ldr   r12, [r1, #-12]
    lsl   r5, r12, #16
    sub   r5, r6, r5, asr #16      @ moved in x
    sub   r12, r7, r12, asr #16    @ moved in y
    add   r8, r8, #1
    push  {r5, r12}
    adds  r5, r5, r10
    rsbmi r5, r5, #0
    adds  r12, r12, r11
    rsbmi r12, r12, #0
    add   r5, r5, r12
    cmp   r5, r9
    movlt r9, r5
    popge {r5, r12}
    bge   1b
    pop   {r5, r12}
    str   r5, [r4, #BESTX]
    str   r12, [r4, #BESTY]
    ldr   r5, [r1, #-4]
    str   r5, [r4, #BESTMOVE]
    b     1b
3:  mov   r5, #0
    str   r5, [r4, #MOVED]
    cmp   r8, #0
    beq   level
    ldr   r5, [r4, #BESTX]
    ldr   r12, [r4, #BESTY]
    add   r1, r5, r10              @ in the level, or on the screen
    lsl   r1, r1, #16
    add   r2, r12, r11
    lsl   r2, r2, #16
    orr   r2, r2, r1, lsr #16
    str   r2, [r4, #MOVED]
    cmp   r8, #1
    bhi   many
    cmp   r9, #8
    ble   alone
    ldr   r6, [r4, #BESTMOVE]      @ a longer move goes on from the last one: at least half of it, the same way. If not,
    asr   r1, r1, #16              @ it is another use of the same picture (the digits of a clock)
    lsl   r7, r6, #16
    asr   r7, r7, #16
    asr   r6, r6, #16
    asr   r2, r2, #16
    mul   r0, r1, r7
    mla   r0, r2, r6, r0           @ now . before
    mul   r9, r1, r1
    mla   r9, r2, r2, r9           @ now . now
    cmp   r9, r0, lsl #1
    bgt   level
alone:
    add   r1, r5, #48              @ alone: any move that is not a jump
    cmp   r1, #96
    addls r1, r12, #48
    cmpls r1, #96
    bls   out
    b     level
many:
    tst   r3, #WORLD
    movne r1, #12                  @ (rings are 16 apart or more)
    moveq r1, #5                   @ the boost gauge's parts, 6 apart
    cmp   r9, r1
    ble   out
level:
    rsb   r5, r10, #0
    rsb   r12, r11, #0
out:
    asr   r12, r12, #1
    lsl   r0, r5, #15
    lsr   r0, r0, #16
    orr   r0, r0, r12, lsl #16
    pop   {r4-r11, pc}

@ Camera of the sprites (pixels, shake included, one per engine), and whether this step can be mixed with the last one.
CAMERAS:
    push  {r5-r8, lr}
    ldr   r8, [r4, #VALID]
    ldr   r0, =GAME
    ldr   r0, [r0, #8]             @ which engine is on top
    ldr   r1, [r4, #OLDTOP]
    str   r0, [r4, #OLDTOP]
    cmp   r0, r1
    movne r8, #0
    ldr   r5, =0x02139600          @ shake +0, +2; cameras +0x20
    add   r6, r4, #CAMP
    add   r7, r4, #CAMD
    mov   r3, #0
1:  add   r0, r5, r3, lsl #2
    ldr   r0, [r0, #0x20]
    lsl   r1, r3, #1
    and   r1, r1, #2
    ldrsh r1, [r5, r1]
    rsb   r0, r1, r0, asr #12
    ldr   r1, [r6]
    str   r0, [r6], #4
    sub   r0, r0, r1
    str   r0, [r7], #4
    add   r0, r0, #64              @ the camera jumped
    cmp   r0, #128
    movhi r8, #0
    add   r3, r3, #1
    cmp   r3, #4
    bne   1b
    str   r8, [r4, #MIX]
    ldr   r5, =LINETABLES          @ which tables have been made again in this step, and in the last one
    mov   r3, #0
    mov   r2, #0
2:  ldrh  r0, [r5, #0x12]
    and   r0, r0, #3
    cmp   r0, #3                   @ on, and with new lines
    moveq r0, #1
    orreq r2, r2, r0, lsl r3
    add   r5, r5, #0x14
    add   r3, r3, #1
    cmp   r3, #4
    bne   2b
    ldr   r0, [r4, #TABNOW]
    str   r0, [r4, #TABOLD]
    str   r2, [r4, #TABNOW]
    pop   {r5-r8, pc}

@ Everything that is shown through registers and memory, half way. r4 = DATA.
@ OLD + 0x20 * engine: backgrounds of the last step; SAVE + 0x20 * engine: the real ones of this step.
PLACES:
    push  {r5-r11, lr}
    mov   r5, #0
engine:
    ldr   r6, =SCREENS
    ldr   r6, [r6, r5, lsl #2]
    ldr   r7, =OLD
    add   r7, r7, r5, lsl #5
    add   r8, r7, #SAVE-OLD
    ldmia r6, {r0-r3}              @ x, y of the four backgrounds, 16 bits each
    stmia r8!, {r0-r3}
    stmia r8, {r0-r3}              @ SAVE + 0x10: what the picture in between uses
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    beq   sprites
    mov   r3, #0
1:  ldrh  r0, [r6, r3]
    ldrh  r1, [r7, r3]
    sub   r1, r0, r1
    lsl   r1, r1, #23
    asr   r1, r1, #23              @ they repeat every 512
    add   r12, r7, #0x10           @ OLD + 0x10: how much each one moved in the last step
    ldrsh r2, [r12, r3]
    cmp   r1, #0
    beq   2f
    eors  r10, r1, r2              @ a pattern that starts again (7, 0): it seems to go back, by its length less a step
    bpl   2f
    sub   r10, r1, r2
    tst   r10, #7
    moveq r1, r2
2:  strh  r1, [r12, r3]
    add   r2, r1, #64
    cmp   r2, #128
    addls r1, r1, #1
    subls r0, r0, r1, asr #1
    strlsh r0, [r6, r3]
    strlsh r0, [r8, r3]
    add   r3, r3, #2
    cmp   r3, #16
    bne   1b
sprites:
    ldr   r9, =POOLS
    ldr   r9, [r9, r5, lsl #2]
    add   r9, r9, #8               @ OAM of this step
    ldr   r10, =REALOAM
    add   r10, r10, r5, lsl #10
    mov   r0, r9
    mov   r1, r10
    mov   r2, #0x400
    bl    COPY
    ldr   r10, =SLOTS
    add   r10, r10, r5, lsl #9
    add   r10, r10, r5, lsl #2
    ldr   r11, [r10], #4
4:  subs  r11, r11, #1
    bmi   6f
    ldr   r1, [r10], #4
    cmp   r1, #0
    addeq r9, r9, #8
    beq   4b
    ldrb  r0, [r9]                 @ y: 0-255, 192 and more is above the screen
    sub   r2, r0, r1, asr #16
    and   r2, r2, #0xFF
    and   r3, r0, r2
    tst   r3, #0x80
    beq   5f
    eor   r3, r0, r2
    tst   r3, #0x40                @ from above to below: it would come in at the other side, leave it
    bne   7f
5:  strb  r2, [r9]
7:  ldrh  r0, [r9, #2]
    lsl   r1, r1, #16
    sub   r2, r0, r1, asr #16
    ldr   r3, =0x1FF
    and   r2, r2, r3
    bic   r0, r0, r3
    orr   r0, r0, r2
    strh  r0, [r9, #2]
    add   r9, r9, #8
    b     4b
6:  add   r5, r5, #1
    cmp   r5, #2
    bne   engine
    bl    LINES
    bl    GROUNDOK
    ldr   r0, [r4, #GROUNDON]
    cmp   r0, #0
    blne  GROUNDHALF
    pop   {r5-r11, pc}

@ Backgrounds with their own place on each line: a table that goes to a scroll register by DMA, one after the other. Three
@ kinds: x and y (4 bytes per line), only x, only y. The same line of the background is looked for in the last
@ step's table. With only x, y is the background's own.
@ r5 = table, r6 = its object, r7 = this step's lines, r8 = last step's, r9 = result, r10 = line.
LINES:
    push  {r5-r11, lr}
    mov   r5, #0
table:
    mov   r0, #0
    add   r1, r4, #LINEPTR
    str   r0, [r1, r5, lsl #2]
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    ldrne r0, [r4, #TABNOW]
    ldrne r1, [r4, #TABOLD]
    andne r0, r0, r1
    movne r1, #1
    andnes r0, r0, r1, lsl r5
    beq   nolines
    ldr   r6, =LINETABLES
    add   r6, r6, r5, lsl #4
    add   r6, r6, r5, lsl #2
    ldr   r0, [r6]                 @ a scroll register: 0x10 to 0x1E
    and   r1, r0, #0xF0
    cmp   r1, #0x10
    bne   nolines
    ldrh  r1, [r6, #0x10]
    add   r2, r6, #4
    ldr   r7, [r2, r1, lsl #2]
    ldr   r9, =LINETAB
    add   r9, r9, r5, lsl #9       @ 0x300 each
    add   r9, r9, r5, lsl #8
    str   r9, [r2, r1, lsl #2]
    eor   r1, r1, #1
    ldr   r8, [r2, r1, lsl #2]
    add   r1, r4, #LINEPTR
    str   r7, [r1, r5, lsl #2]
    ldr   r1, [r6, #0xC]
    cmp   r1, #4
    beq   both
    tst   r0, #2
    bne   onlyy
    ldr   r1, =OLD                 @ only x: how much y moved
    tst   r0, #0x1000
    addne r1, r1, #0x20
    and   r0, r0, #0xC
    add   r1, r1, r0
    ldrh  r2, [r1, #2]
    add   r1, r1, #SAVE-OLD
    ldrh  r3, [r1, #2]
    sub   r3, r3, r2
    lsl   r3, r3, #23
    asr   r3, r3, #23
    add   r2, r3, #64
    cmp   r2, #128
    movhi r3, #0
    add   r11, r3, #1
    asr   r11, r11, #1             @ from here to now
    sub   r6, r3, r11              @ and from before
    mov   r10, #0
1:  subs  r0, r10, r11
    movmi r0, #0
    cmp   r0, #191
    movgt r0, #191
    lsl   r0, r0, #1
    ldrh  r1, [r7, r0]
    adds  r0, r10, r6
    movmi r0, #0
    cmp   r0, #191
    movgt r0, #191
    lsl   r0, r0, #1
    ldrh  r2, [r8, r0]
    bl    HALF9
    add   r0, r9, r10, lsl #1
    strh  r1, [r0]
    add   r10, r10, #1
    cmp   r10, #192
    bne   1b
    b     nolines
onlyy:
    mov   r10, #0
1:  ldrh  r1, [r7, r10]
    ldrh  r2, [r8, r10]
    bl    HALF9
    strh  r1, [r9, r10]
    add   r10, r10, #2
    cmp   r10, #384
    bne   1b
    b     nolines
both:
    mov   r10, #0
1:  add   r0, r7, r10, lsl #2
    ldrh  r1, [r0, #2]             @ y places of this line now and before
    add   r0, r8, r10, lsl #2
    ldrh  r2, [r0, #2]
    sub   r3, r1, r2
    lsl   r3, r3, #23
    asr   r3, r3, #23
    add   r12, r3, #64
    cmp   r12, #128
    movhi r3, #0
    add   r12, r3, #1
    asr   r12, r12, #1             @ from here to now
    sub   r11, r1, r12             @ y in between
    subs  r0, r10, r12             @ line where the same part is now
    movmi r0, #0
    cmp   r0, #191
    movgt r0, #191
    ldr   r1, [r7, r0, lsl #2]
    sub   r0, r3, r12
    adds  r0, r10, r0              @ and where it was
    movmi r0, #0
    cmp   r0, #191
    movgt r0, #191
    ldr   r2, [r8, r0, lsl #2]
    bl    HALF9
    lsl   r1, r1, #16
    lsr   r1, r1, #16
    orr   r1, r1, r11, lsl #16
    str   r1, [r9, r10, lsl #2]
    add   r10, r10, #1
    cmp   r10, #192
    bne   1b
nolines:
    add   r5, r5, #1
    cmp   r5, #4
    bne   table
    pop   {r5-r11, pc}

@ r1 = now, r2 = before (they repeat every 512): r1 half way. Changes r2, r12.
HALF9:
    sub   r2, r1, r2
    lsl   r2, r2, #23
    asr   r2, r2, #23
    add   r12, r2, #64
    cmp   r12, #128
    addls r2, r2, #1
    subls r1, r1, r2, asr #1
    bx    lr

@ After the picture in between: the real places of this step.
PLACES_BACK:
    push  {r5-r11, lr}
    mov   r5, #0
1:  ldr   r6, =SCREENS
    ldr   r6, [r6, r5, lsl #2]
    ldr   r7, =SAVE
    add   r7, r7, r5, lsl #5
    mov   r3, #0
    add   r12, r7, #0x10
3:  ldrh  r0, [r6, r3]             @ some scenes scroll in a task of the VBlank work: that is newer
    ldrh  r1, [r12, r3]
    cmp   r0, r1
    ldreqh r0, [r7, r3]
    streqh r0, [r6, r3]
    add   r3, r3, #2
    cmp   r3, #16
    bne   3b
    ldr   r0, =REALOAM
    add   r0, r0, r5, lsl #10
    ldr   r1, =POOLS
    ldr   r1, [r1, r5, lsl #2]
    add   r1, r1, #8
    mov   r2, #0x400
    bl    COPY
    add   r5, r5, #1
    cmp   r5, #2
    bne   1b
    mov   r5, #0
    ldr   r6, =LINETABLES
2:  add   r1, r4, #LINEPTR
    ldr   r0, [r1, r5, lsl #2]
    cmp   r0, #0
    ldrneh r1, [r6, #0x10]         @ the VBlank handler has changed the index: the slot is the other one
    eorne r1, r1, #1
    addne r1, r6, r1, lsl #2
    strne r0, [r1, #4]
    add   r6, r6, #0x14
    add   r5, r5, #1
    cmp   r5, #4
    bne   2b
    ldr   r0, [r4, #GROUNDON]
    cmp   r0, #0
    blne  GROUNDSECOND
    bl    KEEP
    pop   {r5-r11, pc}
GROUNDSECOND:
    push  {lr}
    b     GROUNDAGAIN

@ When there is no picture in between.
PLACES_KEEP:
    push  {lr}
    bl    GROUNDOK
    ldr   r0, [r4, #GROUNDON]
    cmp   r0, #0
    blne  GPLACES
    bl    GROUNDREAL
    bl    KEEP
    pop   {pc}

@ Start of a step, before its logic: the backgrounds' places on the screen now. (Not at the end of the last step: some
@ scenes scroll in a task of the VBlank work.)
SHOWN:
    push  {r4-r7, lr}
    ldr   r4, =SCREENS
    ldr   r5, =OLD
    ldmia r4, {r6, r7}
    ldmia r6, {r0-r3}
    stmia r5, {r0-r3}
    add   r5, r5, #0x20
    ldmia r7, {r0-r3}
    stmia r5, {r0-r3}
    pop   {r4-r7, pc}

@ Remember where the ground was in this step for the next one.
KEEP:
    push  {r5-r7, lr}
    mov   r5, #0
1:  ldr   r7, =GP
    add   r7, r7, r5, lsl #5
    ldmia r7, {r0-r3}
    add   r7, r7, #0x10
    stmia r7, {r0-r3}
    add   r5, r5, #1
    cmp   r5, #2
    bne   1b
    ldr   r0, [r4, #GROUNDON]
    str   r0, [r4, #OLDGROUND]
    pop   {r5-r7, pc}

@ r0 = from, r1 = to, r2 = bytes (multiple of 32). Changes r0-r3, r12.
COPY:
    push  {r4-r9}
1:  ldmia r0!, {r3-r9, r12}
    stmia r1!, {r3-r9, r12}
    subs  r2, r2, #32
    bne   1b
    pop   {r4-r9}
    bx    lr
    .ltorg
