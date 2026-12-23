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

@ Entries of the game's four functions that draw a sprite (r0 = animator).
.macro DRAW name, back
\name:
    ldr   r12, =DATA
    ldr   r12, [r12, #REC]
    cmp   r12, #0
    beq   1f
    push  {r0-r5, lr}
    bl    RECSPR
    pop   {r0-r5, lr}
1:  push  {r4-r11, lr}
    ldr   r12, =\back
    bx    r12
.endm
    DRAW DRAW_A, 0x02032D30
    DRAW DRAW_B, 0x02032484
    DRAW DRAW_C, 0x0206B248
    DRAW DRAW_D, 0x0206AA3C

@ The two functions that draw on both screens use a copy on the stack: their own object is in r7 or sb.
RECSPR:
    ldr   r5, [sp, #24]            @ who draws
    ldr   r1, [r0]                 @ engine
    ldr   r3, [r0, #4]             @ x | y << 16
    ldr   r12, =0x02032D14
    cmp   r5, r12
    moveq r0, r7
    ldr   r12, =0x02032468
    cmp   r5, r12
    moveq r0, r9
    mov   r4, #0
    ldr   r12, =0x0206B768
    sub   r12, r5, r12
    cmp   r12, #0x5A0
    bcs   ADDREC
    tst   r6, #0x80                @ drawn by an object: placed with the camera unless this flag is set
    moveq r4, #WORLD
ADDREC:                            @ r0 = animator, r1 = engine, r3 = place, r4 = flags
    ldr   r12, =DATA
    ldr   r12, [r12, #SPRCUR]
    add   r12, r12, r1, lsl #12
    ldr   r2, =0x02072C78
    ldr   r2, [r2, r1, lsl #2]
    add   r2, r2, #0x800
    ldrh  r2, [r2, #0x9C]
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

@ ENTRY: entry of 0x02036BFC (new entry in the sprite pool; r0 = engine). The score, time and rings at the top
@ ask for theirs directly: a record without animator, which does not move.
ENTRY:
    ldr   r12, =DATA
    ldr   r12, [r12, #REC]
    cmp   r12, #0
    beq   1f
    ldr   r12, =0x02032480
    sub   r12, lr, r12
    cmp   r12, #0xE00
    bcc   1f
    ldr   r12, =0x0206AA38
    sub   r12, lr, r12
    cmp   r12, #0xD30
    bcc   1f
    push  {r0-r4, lr}
    mov   r1, r0
    mov   r0, #0
    mov   r3, #0
    mov   r4, #0
    bl    ADDREC
    pop   {r0-r4, lr}
1:  push  {lr}
    ldr   r12, =0x02036C00
    bx    r12

@ OAM: sites 0x02000BEC and 0x02000BF4, were `bl 0x02036A0C` (r0 = engine: sprite pool to OAM order).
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
    ldr   r6, =0x02072C78
    ldr   r6, [r6, r5, lsl #2]
    add   r7, r6, #0x800
    ldrh  r7, [r7, #0x9C]          @ entries in the pool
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
    ldr   r1, =0x14A8
    add   r1, r6, r1               @ heads
    ldr   r2, =0x10AE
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
    ldr   r12, =0x02036A0C
    bx    r12

@ The ground (backgrounds 2 and 3). Its scroll is only the place inside a tile, 0 to 7: the rest is which part of a
@ map in main RAM (64 x 64 tiles, made in each step from the camera's block of 64 pixels on) is copied to VRAM.
@ So the picture in between needs its own part of the map as well as its own scroll.
@ MAPS + 0x20 * engine: x, y of this step in pixels; of the last one; half way; ON | first block x << 8 | y << 16;
@ ON of the last step.
.equ MPX, 0
.equ MQX, 8
.equ MHX, 16
.equ MON, 24
.equ MQON, 28

@ MAPX, MAPY: sites 0x0233B6E0 and 0x0233B72C, were `add r1, r1, r2, asr #8` and `add r0, r3, r0, asr #8` (place in
@ pixels, from which the first block comes). The map begins at the first block of the place half way if it is before.
MAPX:
    add   r1, r1, r2, asr #8
    push  {r0, r2-r4, lr}
    ldr   r2, [sp, #0x20+20]       @ engine
    ldr   r4, =MAPS
    add   r4, r4, r2, lsl #5
    mov   r0, #1
    str   r0, [r4, #MON]
    bl    MAPHALF
    mov   r1, r0
    pop   {r0, r2-r4, pc}
MAPY:
    add   r0, r3, r0, asr #8
    push  {r1-r4, lr}
    ldr   r2, [sp, #0x20+20]
    ldr   r4, =MAPS+4
    add   r4, r4, r2, lsl #5
    mov   r1, r0
    bl    MAPHALF
    pop   {r1-r4, pc}

@ r1 = place, r4 = its axis in MAPS. Returns the lowest of it and the one half way.
MAPHALF:
    str   r1, [r4, #MPX]
    str   r1, [r4, #MHX]
    mov   r0, r1
    ldr   r2, =DATA
    ldr   r3, [r2, #REC]
    cmp   r3, #0
    ldrne r3, [r2, #VALID]
    cmpne r3, #0
    bxeq  lr
    ldr   r2, =MAPS
    tst   r4, #0x20
    addne r2, r2, #0x20
    ldr   r3, [r2, #MQON]          @ also made in the last step
    cmp   r3, #0
    bxeq  lr
    ldr   r2, [r4, #MQX]
    sub   r2, r1, r2
    add   r3, r2, #64
    cmp   r3, #128
    bxhi  lr
    add   r2, r2, #1
    subs  r2, r1, r2, asr #1
    bxmi  lr
    str   r2, [r4, #MHX]
    cmp   r2, r1
    movlt r0, r2
    bx    lr

@ MAPTILE: site 0x0233B8E4, was `and r2, r1, #7` and, after it, `and r1, r0, #7` (first tile to copy, from the
@ place in tiles: r1, r0). r6 = engine. The game looks at the flags after it.
MAPTILE:
    push  {r3-r5, lr}
    mrs   r3, cpsr
    push  {r3}
    ldr   r3, =MAPS
    add   r3, r3, r6, lsl #5
    and   r2, r1, #7
    and   r12, r0, #7
    ldr   r4, [r3, #MPX]           @ how many blocks after the first one of the map
    ldr   r5, [r3, #MHX]
    cmp   r4, #0
    cmpge r5, #0
    blt   1f
    asr   r4, r4, #6
    subs  r4, r4, r5, asr #6
    addgt r2, r2, r4, lsl #3
1:  ldr   r4, [r3, #MPX+4]
    ldr   r5, [r3, #MHX+4]
    cmp   r4, #0
    cmpge r5, #0
    blt   2f
    asr   r4, r4, #6
    subs  r4, r4, r5, asr #6
    addgt r12, r12, r4, lsl #3
2:  mov   r1, r12
    pop   {r3}
    msr   cpsr_f, r3
    pop   {r3-r5, pc}

@ In PLACES: the copies that wait for the VBlank take the part half way, and are kept to be asked for again.
@ r5 = engine, r6 = screen. The backgrounds' places inside a tile too.
MAPMIX:
    push  {r5-r11, lr}
    ldr   r7, =MAPS
    add   r7, r7, r5, lsl #5
    ldr   r0, [r7, #MON]
    cmp   r0, #0
    beq   3f
    ldmia r7, {r0, r1}
    add   r9, r6, #0x30            @ do the backgrounds show the ground? While an act presents itself they do not
    and   r2, r0, #7
    and   r3, r1, #7
    lsl   r2, r2, #8
    lsl   r3, r3, #8
    mov   r10, #0
1:  ldmia r9, {r8, r12}
    cmp   r8, r2
    cmpeq r12, r3
    moveq r10, #1
    add   r9, r9, #16
    add   r8, r6, #0x40
    cmp   r9, r8
    beq   1b
    cmp   r10, #0
    streq r10, [r7, #MON]          @ (nor is there a last place for the next step)
    beq   3f
    ldr   r2, [r7, #MHX]
    ldr   r3, [r7, #MHX+4]
    asr   r8, r2, #3               @ from the real part to the one half way, in bytes of the map
    sub   r8, r8, r0, asr #3
    asr   r9, r3, #3
    sub   r9, r9, r1, asr #3
    add   r8, r8, r9, lsl #6
    lsl   r8, r8, #1
    and   r0, r0, #7
    and   r2, r2, #7
    sub   r0, r2, r0
    and   r1, r1, #7
    and   r3, r3, #7
    sub   r1, r3, r1
    add   r9, r6, #0x30
    mov   r10, #2
1:  ldmia r9, {r2, r3}
    add   r2, r2, r0, lsl #8
    add   r3, r3, r1, lsl #8
    stmia r9, {r2, r3}
    add   r9, r9, #16
    subs  r10, r10, #1
    bne   1b
    ldr   r9, =0x0236AAD8
    mov   r0, #0x64
    mla   r9, r5, r0, r9
    add   r9, r9, #0x24
    ldmia r9, {r9, r10}            @ the two maps
    ldr   r11, =0x02250440         @ list of copies
2:  ldr   r11, [r11]
    cmp   r11, #0
    beq   3f
    ldrh  r0, [r11, #4]
    cmp   r0, #0
    bne   2b
    ldr   r0, [r11, #0x14]
    cmp   r0, r9
    cmpne r0, r10
    bne   2b
    ldr   r12, =NODES
    ldr   r3, [r12]
    cmp   r3, #4
    bcs   3f
    add   r2, r3, #1
    str   r2, [r12], #4
    rsb   r3, r3, r3, lsl #3       @ 7 words each
    add   r12, r12, r3, lsl #2
    add   lr, r11, #4
    ldmia lr, {r0-r3, r5-r7}
    stmia r12, {r0-r3, r5-r7}
    add   r7, r7, r8
    str   r7, [r11, #0x1C]
    b     2b
3:  pop   {r5-r11, pc}

@ In PLACES_BACK: the same copies again, of the real part.
MAPAGAIN:
    push  {r4-r9, lr}
    ldr   r8, =NODES
    ldr   r9, [r8]
    mov   r0, #0
    str   r0, [r8], #4
1:  subs  r9, r9, #1
    bmi   2f
    ldr   r12, =0x02035C58         @ a new place in the list
    blx   r12
    cmp   r0, #0
    beq   2f
    ldmia r8!, {r1-r7}
    add   r0, r0, #4
    stmia r0, {r1-r7}
    b     1b
2:  pop   {r4-r9, pc}

@ In PLACES_KEEP: this step's places are the last ones for the next.
MAPKEEP:
    ldr   r12, =MAPS
    mov   r3, #2
1:  ldmia r12, {r0, r1}
    add   r2, r12, #MQX
    stmia r2, {r0, r1}
    ldr   r0, [r12, #MON]
    str   r0, [r12, #MQON]
    mov   r0, #0
    str   r0, [r12, #MON]
    add   r12, r12, #0x20
    subs  r3, r3, #1
    bne   1b
    bx    lr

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

@ Cameras (world place / 256, one per engine) and whether this step can be mixed with the last one at all.
CAMERAS:
    ldr   r0, [r4, #MENU]          @ the menus have no camera: what is there is not one
    cmp   r0, #0
    beq   1f
    mov   r0, #0
    add   r1, r4, #CAMD
    str   r0, [r1]
    str   r0, [r1, #4]
    str   r0, [r1, #8]
    str   r0, [r1, #12]
    ldr   r0, [r4, #VALID]
    str   r0, [r4, #MIX]
    bx    lr
1:  push  {r5-r8, lr}
    ldr   r5, =0x0236AAD8
    add   r6, r4, #CAMP
    add   r7, r4, #CAMD
    ldr   r8, [r4, #VALID]
    ldr   r0, [r5, #0xC8]          @ the screens are about to change places
    tst   r0, #0x200
    movne r8, #0
    mov   r3, #2
1:  mov   r2, #4
2:  ldr   r0, [r5, r2]
    asr   r0, r0, #8
    ldr   r1, [r6]
    str   r0, [r6], #4
    sub   r0, r0, r1
    str   r0, [r7], #4
    add   r0, r0, #64              @ the camera jumped
    cmp   r0, #128
    movhi r8, #0
    add   r2, r2, #4
    cmp   r2, #8
    bls   2b
    add   r5, r5, #0x64
    subs  r3, r3, #1
    bne   1b
    str   r8, [r4, #MIX]
    pop   {r5-r8, pc}

@ Everything that is shown through registers and memory, half way. r4 = DATA.
@ OLD + 0x20 * engine: backgrounds of the last step; SAVE + 0x20 * engine: the real ones of this step.
PLACES:
    push  {r5-r11, lr}
    mov   r5, #0
engine:
    ldr   r6, =0x02072C78
    ldr   r6, [r6, r5, lsl #2]
    ldr   r7, =OLD
    add   r7, r7, r5, lsl #5
    add   r8, r7, #SAVE-OLD
    ldmia r6, {r0-r3}              @ x, y of the four backgrounds, 16 bits each
    stmia r8, {r0-r3}
    add   r9, r6, #0x30
    ldmia r9, {r0, r1}
    add   r9, r6, #0x40
    ldmia r9, {r2, r3}
    add   r9, r8, #16
    stmia r9, {r0-r3}
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    beq   sprites
    mov   r3, #0
1:  ldrh  r0, [r6, r3]
    ldrh  r1, [r7, r3]
    sub   r1, r0, r1
    lsl   r1, r1, #23
    asr   r1, r1, #23              @ they repeat every 512
    add   r2, r1, #64
    cmp   r2, #128
    addls r1, r1, #1
    subls r0, r0, r1, asr #1
    strhls r0, [r6, r3]
    add   r3, r3, #2
    cmp   r3, #16
    bne   1b
    bl    MAPMIX
    ldr   r3, =MAPS
    add   r3, r3, r5, lsl #5
    ldr   r3, [r3, #MON]
    cmp   r3, #0
    bne   sprites                  @ done
    mov   r3, #0
2:  add   r9, r6, #0x30            @ backgrounds 2 and 3: x, y with 8 bits of fraction
    tst   r3, #8
    addne r9, r9, #16
    add   r10, r8, #16
    ldr   r0, [r10, r3]
    add   r10, r7, #16
    ldr   r1, [r10, r3]
    sub   r1, r0, r1
    lsl   r1, r1, #15
    asr   r1, r1, #15              @ 512 * 256
    add   r2, r1, #64*256
    cmp   r2, #128*256
    bhi   3f
    add   r1, r1, #0x100
    asr   r1, r1, #1
    bic   r1, r1, #0xFF
    sub   r0, r0, r1
    and   r2, r3, #4
    str   r0, [r9, r2]
3:  add   r3, r3, #4
    cmp   r3, #16
    bne   2b
sprites:
    ldr   r9, =0x8A8
    add   r9, r6, r9               @ OAM of this step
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
6:  bl    LINES
    add   r5, r5, #1
    cmp   r5, #2
    bne   engine
    bl    WATER
    pop   {r5-r11, pc}

@ Backgrounds with their own place on each line (a table that goes to BG1's place by DMA): the same line of the
@ background is looked for in the last step's table. r5 = engine.
LINES:
    push  {r4-r11, lr}
    mov   r0, #0
    add   r1, r4, #LINEPTR
    str   r0, [r1, r5, lsl #2]
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    beq   nolines
    ldr   r0, =0x02087CC4
    ldr   r0, [r0]
    mov   r1, #0x1400              @ on, and there is a new table
    lsl   r1, r1, r5
    bic   r2, r1, r0
    cmp   r2, #0
    bne   nolines
    ldr   r2, [r4, #OLDFLAGS]      @ and it was already on
    tst   r2, r1
    beq   nolines
    ldr   r6, =0x02087CDC
    add   r6, r6, r5, lsl #4
    add   r6, r6, r5, lsl #2
    ldr   r0, [r6, #0xC]
    cmp   r0, #4
    bne   nolines
    ldrh  r0, [r6]
    cmp   r0, #0x14
    bne   nolines
    ldr   r0, [r6, #0x10]
    add   r7, r6, #4
    add   r7, r7, r0, lsl #2       @ slot of the new table
    eor   r0, r0, #1
    add   r8, r6, r0, lsl #2
    ldr   r8, [r8, #4]             @ the last step's table
    add   r1, r4, #LINEPTR
    ldr   r0, [r7]
    str   r0, [r1, r5, lsl #2]
    ldr   r9, =LINETAB
    add   r9, r9, r5, lsl #10
    str   r9, [r7]
    mov   r7, r0                   @ this step's table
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
    sub   r0, r10, r12             @ line where the same part is now
    cmp   r0, #0
    movlt r0, #0
    cmp   r0, #191
    movgt r0, #191
    ldr   r1, [r7, r0, lsl #2]
    sub   r0, r3, r12
    add   r0, r10, r0              @ and where it was
    cmp   r0, #0
    movlt r0, #0
    cmp   r0, #191
    movgt r0, #191
    ldr   r2, [r8, r0, lsl #2]
    sub   r2, r1, r2
    lsl   r2, r2, #23
    asr   r2, r2, #23
    add   r12, r2, #64
    cmp   r12, #128
    addls r2, r2, #1
    subls r1, r1, r2, asr #1
    lsl   r1, r1, #16
    lsr   r1, r1, #16
    orr   r1, r1, r11, lsl #16
    str   r1, [r9, r10, lsl #2]
    add   r10, r10, #1
    cmp   r10, #192
    bne   1b
nolines:
    pop   {r4-r11, pc}

@ Zone 2: the line where the palettes change to the ones under water, per engine. The game's object: +4 state
@ (1 = the line is on screen), +8 line.
WATER:
    mov   r0, #0
    str   r0, [r4, #WOBJ]
    ldr   r0, [r4, #MIX]
    cmp   r0, #0
    ldrne r0, [r4, #MENU]
    eorsne r0, r0, #1
    bxeq  lr
    ldr   r1, =0x0236AC18
    ldr   r1, [r1]
    lsr   r0, r1, #22
    cmp   r0, #0x02000000 >> 22
    bxne  lr
    str   r1, [r4, #WOBJ]
    ldrh  r0, [r1, #8]
    str   r0, [r4, #WLINE]
    push  {r5, r6, lr}
    add   r5, r4, #OLDWATER
    mov   r6, #2
1:  ldrb  r0, [r1, #4]             @ on screen in both steps
    ldrb  r2, [r5]
    cmp   r0, #1
    cmpeq r2, #1
    bne   2f
    ldrb  r0, [r1, #8]
    ldrb  r2, [r5, #2]
    sub   r2, r0, r2
    sub   r0, r0, r2, asr #1
    strb  r0, [r1, #8]
2:  add   r1, r1, #1
    add   r5, r5, #1
    subs  r6, r6, #1
    bne   1b
    pop   {r5, r6, pc}

@ After the picture in between: the real places of this step.
PLACES_BACK:
    push  {r5-r11, lr}
    mov   r5, #0
1:  ldr   r6, =0x02072C78
    ldr   r6, [r6, r5, lsl #2]
    ldr   r7, =SAVE
    add   r7, r7, r5, lsl #5
    ldmia r7!, {r0-r3}
    stmia r6, {r0-r3}
    ldmia r7, {r0-r3}
    add   r8, r6, #0x30
    stmia r8, {r0, r1}
    add   r8, r6, #0x40
    stmia r8, {r2, r3}
    ldr   r0, =REALOAM
    add   r0, r0, r5, lsl #10
    ldr   r1, =0x8A8
    add   r1, r6, r1
    mov   r2, #0x400
    bl    COPY
    add   r1, r4, #LINEPTR
    ldr   r0, [r1, r5, lsl #2]
    cmp   r0, #0
    beq   3f
    ldr   r6, =0x02087CDC          @ the VBlank handler has changed the index: the slot is the other one
    add   r6, r6, r5, lsl #4
    add   r6, r6, r5, lsl #2
    ldr   r1, [r6, #0x10]
    eor   r1, r1, #1
    add   r6, r6, r1, lsl #2
    str   r0, [r6, #4]
3:  add   r5, r5, #1
    cmp   r5, #2
    bne   1b
    ldr   r1, [r4, #WOBJ]
    cmp   r1, #0
    ldrne r0, [r4, #WLINE]
    strhne r0, [r1, #8]
    bl    MAPAGAIN
    pop   {r5-r11, lr}


@ Remember this step's real places for the next one.
PLACES_KEEP:
    push  {r5-r8, lr}
    bl    MAPKEEP
    mov   r5, #0
1:  ldr   r6, =0x02072C78
    ldr   r6, [r6, r5, lsl #2]
    ldr   r7, =OLD
    add   r7, r7, r5, lsl #5
    ldmia r6, {r0-r3}
    stmia r7!, {r0-r3}
    add   r8, r6, #0x30
    ldmia r8, {r0, r1}
    add   r8, r6, #0x40
    ldmia r8, {r2, r3}
    stmia r7, {r0-r3}
    add   r5, r5, #1
    cmp   r5, #2
    bne   1b
    ldr   r0, =0x02087CC4
    ldr   r0, [r0]
    str   r0, [r4, #OLDFLAGS]
    mov   r2, #0
    ldr   r1, [r4, #MENU]
    cmp   r1, #0
    ldreq r1, =0x0236AC18
    ldreq r1, [r1]
    movne r1, #0
    lsr   r0, r1, #22
    cmp   r0, #0x02000000 >> 22
    ldrheq r2, [r1, #4]
    ldrheq r3, [r1, #8]
    orreq r2, r2, r3, lsl #16
    str   r2, [r4, #OLDWATER]      @ states of both engines, then lines
    pop   {r5-r8, pc}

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
