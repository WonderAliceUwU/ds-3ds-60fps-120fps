@ Menus at 120 pictures a second. A turn of the scene loop is logic, wait, the VBlank's work (copies, registers,
@ sprites). The game calls the function at 0x02175584, never set, at four points of every turn: CALLB takes them.
@
@   VBlank S                        S+1 (display)                              S+2 (display)
@   | logic; 3D written down         | the game's VBlank work, new places       | next turn
@   | WAIT: 3D sent half way, swap   | END: places half way; real 3D, swap;     |
@   |                                |      wait; real places                   |
@   | shows: last real state         | shows: half way                          | shows: the real state, on time
@
@ - The positions of backgrounds and windows cannot be read back, so the menus' functions write them to SHADOW
@   instead (TABLE: the words of the game that hold the registers' addresses). END passes them on in every scene.
@ - The 3D goes through three places of the engine (0x01FF9128, 0x01FF9190, 0x0214D044). They are changed only
@   between START and WAIT of a menu turn.
@ - Races come through RENDER (frame.s) and are left alone here.

@ r0 = 0 start, 1 before the wait, 2 after it, 3 end of the turn
MENU:
    push  {r3-r11, lr}
    ldr   r4, =DATA
    ldr   r5, =DATA2
    ldr   r1, [r5, #INIT]
    ldr   r2, =MAGIC
    cmp   r1, r2
    blne  M_INIT
    cmp   r0, #1
    blo   M_START
    beq   M_WAIT
    cmp   r0, #3
    beq   M_END
m_out:
    pop   {r3-r11, pc}

M_INIT:                            @ r2 = MAGIC. Keeps r0
    ldr   r1, =SHADOW
    ldr   r3, =SENT << 16 | SENT
    ldr   r6, =VELR
1:  str   r3, [r1], #4
    cmp   r1, r6
    bne   1b
    mov   r3, #0
    mov   r1, r5
    ldr   r6, =SHADOW
1:  str   r3, [r1], #4
    cmp   r1, r6
    bne   1b
    ldr   r1, =STREAMA
    str   r1, [r5, #CUR]
    str   r1, [r5, #WEND]
    ldr   r1, =STREAMB
    str   r1, [r5, #PREV]
    ldr   r1, =OAMA
    str   r1, [r5, #COAM]
    add   r1, r1, #0x800
    str   r1, [r5, #POAM]
    add   r1, r1, #0x800
    str   r1, [r5, #CVEL]
    add   r1, r1, #0x400
    str   r1, [r5, #PVEL]
    str   r2, [r5, #INIT]
    bx    lr

M_START:
    ldr   r1, =TABLE               @ registers' addresses -> SHADOW, where they are still the game's
    ldr   r2, =TABLEEND
    ldr   r6, =SHADOW - 0x10
1:  ldr   r0, [r1], #4
    ldr   r3, [r0]
    bic   r7, r3, #0x1000
    bic   r7, r7, #0xFF
    cmp   r7, #0x04000000
    bne   2f
    and   r12, r3, #0xFF
    add   r7, r6, r12
    tst   r3, #0x1000
    addne r7, r7, #0x48
    str   r7, [r0]
2:  cmp   r1, r2
    bne   1b
    mov   r0, #0
    str   r0, [r4, #REC]
    ldr   r1, [r5, #COK]
    str   r1, [r5, #POK]
    str   r0, [r5, #COK]
    ldr   r0, [r5, #M120]          @ 3D of this turn: written down
    cmp   r0, #0
    beq   m_out
    ldr   r0, =0x02175580
    ldr   r0, [r0]
    ldrh  r0, [r0, #0xA]
    cmp   r0, #1
    bne   m_out
    ldr   r0, [r5, #CUR]
    ldr   r1, [r5, #PREV]
    str   r0, [r5, #PREV]
    str   r1, [r5, #CUR]
    str   r1, [r5, #WP]
    ldr   r0, [r5, #WEND]
    str   r0, [r5, #PEND]
    mov   r0, #1
    str   r0, [r4, #REC]
    ldr   r1, =0x01FF9128
    adr   r2, recwords
    ldmia r2, {r3, r6, r7, r8}
    str   r3, [r1]
    str   r6, [r1, #0x68]
    ldr   r1, =0x0214D044
    str   r7, [r1]
    b     m_out
recwords:
    .word RW_FIRST, RW_BIG, RW_COPY, 0

@ Stop writing the 3D down. Changes r0, r1.
RECEND:
    mov   r0, #0
    str   r0, [r4, #REC]
    ldr   r1, =0x01FF9128
    ldr   r0, =0xE5816000          @ str r6, [r1]
    str   r0, [r1]
    ldr   r0, =0xEB000027          @ bl 0x01FF9234
    str   r0, [r1, #0x68]
    ldr   r1, =0x0214D044
    ldr   r0, =0xE080C002          @ add r12, r0, r2
    str   r0, [r1]
    ldr   r0, [r5, #WP]
    str   r0, [r5, #WEND]
    bx    lr

@ RENDER calls this at once: the first race turn after a menu.
RECSTOP:
    push  {r3-r11, lr}
    ldr   r4, =DATA
    ldr   r5, =DATA2
    bl    RECEND
    bl    STREAM_REAL
    pop   {r3-r11, pc}

M_WAIT:
    ldr   r0, [r4, #RACING]
    cmp   r0, #0
    bne   m_out
    ldr   r10, [r4, #REC]
    cmp   r10, #0
    blne  RECEND
    mov   r0, #0
    str   r0, [r5, #HALFON]
    str   r0, [r5, #REAL3D]
    ldr   r8, =0x04FFFA80
    ldr   r0, [r8]
    cmp   r0, #2
    bne   mw_plain
    ldr   r0, =0x0217A9E0          @ wireless
    ldr   r0, [r0]
    cmp   r0, #0
    ldrne r0, [r0]
    cmpne r0, #0
    bne   mw_plain
    ldr   r0, =0x02175580
    ldr   r0, [r0]
    ldrh  r0, [r0]                 @ VBlanks a turn
    cmp   r0, #1
    bne   mw_plain
    mov   r0, #2                   @ every turn: a loaded state comes with its own rate
    str   r0, [r8]
    ldr   r7, =0x027FFC3C
    ldr   r0, [r5, #M120]
    ldr   r1, [r4, #HZ]
    mov   r2, #1
    str   r2, [r5, #M120]
    str   r2, [r4, #HZ]
    cmp   r1, #0
    ldr   r1, [r7]
    addeq r1, r1, #1               @ first turn: the display changes at the next VBlank
    streq r1, [r4, #SV]
    beq   mw_real
    ldr   r6, [r4, #SV]
    subs  r2, r1, r6               @ VBlanks since the turn started
    movmi r6, r1
    cmp   r2, #6
    movhs r6, r1
    add   r2, r6, #2
    str   r2, [r4, #SV]
    str   r6, [r5, #S0]
    subs  r2, r1, r6
    beq   mw_half
    cmp   r2, #1
    bleq  MSETBIT                  @ no time for the picture in between
    b     mw_real
mw_half:
    mov   r0, #1
    str   r0, [r5, #HALFON]
    cmp   r10, #0
    beq   m_out                    @ this turn's 3D was already sent
    ldr   r0, =0x04000604          @ polygons sent some other way: they cannot be repeated
    ldr   r0, [r0]
    cmp   r0, #0
    bne   mw_real
    mov   r0, #1
    str   r0, [r5, #REAL3D]
    str   r0, [r5, #COK]
    bl    STREAM_HALF
    b     m_out
mw_plain:
    mov   r0, #0
    str   r0, [r5, #M120]
    ldr   r1, [r4, #HZ]
    str   r0, [r4, #HZ]
    cmp   r1, #0
    movne r0, #1
    strne r0, [r8]
mw_real:
    cmp   r10, #0
    beq   m_out
    mov   r0, #1
    str   r0, [r5, #COK]
    bl    STREAM_REAL
    b     m_out

MSETBIT:
    ldr   r0, =0x02175580
    ldr   r0, [r0]
    ldrb  r1, [r0, #0xD8]
    orr   r1, r1, #1
    strb  r1, [r0, #0xD8]
    bx    lr

M_END:
    ldr   r0, [r4, #RACING]
    cmp   r0, #0
    beq   1f
    ldr   r1, [r5, #RACE2]         @ RACE2D ran this turn: it keeps the sprites
    mov   r0, #0
    str   r0, [r5, #RACE2]
    str   r0, [r5, #HALFON]
    str   r0, [r5, #M120]
    str   r1, [r5, #OAMOK]
1:  ldr   r10, [r5, #HALFON]
    bl    REGS
    ldr   r0, [r4, #RACING]
    cmp   r0, #0
    bne   m_out
    bl    FADES
    bl    OAMS
    cmp   r10, #0
    beq   m_out
    ldr   r7, =0x027FFC3C
    ldr   r6, [r5, #S0]
    ldr   r0, [r7]
    sub   r0, r0, r6
    cmp   r0, #2
    bhs   me_real                  @ the second VBlank is already here
    ldr   r0, [r5, #REAL3D]
    cmp   r0, #0
    beq   1f
    ldr   r12, =0x0214A9D0         @ G3X_Reset, as at the start of a turn
    blx   r12
    bl    STREAM_REAL
    ldr   r0, =0x02175580          @ swap, as in 0x02037658
    ldr   r1, [r0]
    ldr   r1, [r1, #0x6C]
    ldrb  r2, [r1, #3]
    ldrb  r1, [r1, #2]
    orr   r1, r1, r2, lsl #1
    ldr   r0, =0x04000540
    str   r1, [r0]
1:  mov   r0, #1
    mov   r1, #1
    ldr   r12, =0x0200C894         @ wait for the VBlank
    blx   r12
me_real:
    bl    MSETBIT
    ldr   r0, =LATE                @ registers, real values
    ldr   r1, =0x04000010
    mov   r2, #0
1:  ldrh  r3, [r0]
    cmp   r3, #SENT
    strhne r3, [r1]
    add   r0, r0, #2
    add   r1, r1, #2
    add   r2, r2, #1
    cmp   r2, #36
    ldreq r1, =0x04001010
    cmp   r2, #72
    bne   1b
    ldr   r0, =FADEV               @ blending and brightness
    ldr   r1, =0x04000050
    mov   r2, #2
2:  ldrh  r3, [r0, #2]
    strh  r3, [r1, #2]
    ldrh  r3, [r0, #4]
    strh  r3, [r1, #0x1C]
    add   r0, r0, #8
    add   r1, r1, #0x1000
    subs  r2, r2, #1
    bne   2b
    ldr   r0, [r5, #POAM]          @ sprites (this turn's: OAMS changed the buffers over)
    mov   r1, #0x07000000
    bl    COPY2K
    b     m_out

COPY2K:                            @ r0 -> r1. Changes r0-r3, r6-r9, r12
    mov   r12, #0x800
1:  ldmia r0!, {r2, r3, r6-r9}
    stmia r1!, {r2, r3, r6-r9}
    subs  r12, r12, #24
    cmp   r12, #24
    bge   1b
2:  ldr   r2, [r0], #4
    str   r2, [r1], #4
    subs  r12, r12, #4
    bne   2b
    bx    lr

@ Registers written this turn: to the display, half way if there is a picture in between. LATE = what is still due.
@ A background moves the opposite way to a sprite, so its half is rounded the other way: what moves together stays
@ together. A step of more than 18 pixels only counts if the last one went the same way: slides start slower,
@ and what jumps (a cursor in a list, 20) must not be seen in the middle.
REGS:
    push  {r4-r10, lr}
    ldr   r4, =SHADOW
    ldr   r5, =LATE
    ldr   r6, =0x04000010
    mov   r7, #0
1:  ldrh  r0, [r4]                 @ new
    ldr   r3, =SENT
    strh  r3, [r4]
    strh  r3, [r5]
    cmp   r0, r3
    beq   next_
    ldrh  r1, [r4, #LASTR - SHADOW]
    strh  r0, [r4, #LASTR - SHADOW]
    mov   r9, #0                   @ velocity to keep
    ldrsh r8, [r5, #VELR - LATE]
    cmp   r1, r3
    beq   whole
    cmp   r0, r1
    beq   whole
    and   r2, r6, #0xFF
    cmp   r2, #0x40
    bhs   other
    sub   r9, r0, r1
    lsl   r9, r9, #23
    asr   r9, r9, #23
    add   r2, r9, #128
    cmp   r2, #256
    lslhi r9, r9, #24              @ round a map 256 wide
    asrhi r9, r9, #24
    add   r2, r9, #18
    cmp   r2, #36
    bls   5f
    teq   r8, r9                   @ big: same way as the last one
    bmi   whole
    cmp   r8, #0
    beq   whole
5:  cmp   r10, #0
    beq   whole
    strh  r0, [r5]
    rsb   r1, r9, #0
    add   r0, r0, r1, asr #1
    b     whole
other:
    cmp   r10, #0
    beq   whole
    strh  r0, [r5]
    bl    BYTES
whole:
    strh  r9, [r5, #VELR - LATE]
    strh  r0, [r6]
next_:
    add   r4, r4, #2
    add   r5, r5, #2
    add   r6, r6, #2
    add   r7, r7, #1
    cmp   r7, #36
    ldreq r6, =0x04001010
    cmp   r7, #72
    bne   1b
    pop   {r4-r10, pc}

@ r0 = average of two pairs of bytes (r0 new, r1 old). Changes r1-r3.
BYTES:
    lsr   r2, r0, #8
    add   r2, r2, r1, lsr #8
    lsr   r2, r2, #1
    and   r0, r0, #0xFF
    and   r1, r1, #0xFF
    add   r0, r0, r1
    lsr   r0, r0, #1
    orr   r0, r0, r2, lsl #8
    bx    lr

@ Blending (0x52) and brightness (0x6C) can be read back. FADEV: mode, blending, brightness of each screen.
FADES:
    push  {r4-r8, lr}
    ldr   r4, =FADEV
    ldr   r6, =0x04000050
    mov   r7, #2
1:  ldrh  r8, [r6]
    ldrh  r1, [r4]
    strh  r8, [r4]
    ldrh  r0, [r6, #2]
    ldrh  r2, [r4, #2]
    strh  r0, [r4, #2]
    cmp   r1, r8
    cmpeq r10, #1
    bne   2f
    mov   r1, r2
    bl    BYTES
    strh  r0, [r6, #2]
2:  ldrh  r0, [r6, #0x1C]
    ldrh  r1, [r4, #4]
    strh  r0, [r4, #4]
    cmp   r10, #1
    bne   3f
    cmp   r0, r1
    beq   3f
    eor   r2, r0, r1               @ both the same way, or one of them at rest
    tst   r2, #0xC000
    beq   4f
    tst   r0, #0x1F
    tstne r1, #0x1F
    bne   3f
4:  orr   r3, r0, r1
    and   r3, r3, #0xC000
    and   r0, r0, #0x1F
    and   r1, r1, #0x1F
    sub   r2, r0, r1
    add   r2, r2, #4               @ a jump is no fade: black at once hides a scene that is not ready
    cmp   r2, #8
    bhi   3f
    add   r0, r0, r1
    orr   r0, r3, r0, lsr #1
    strh  r0, [r6, #0x1C]
3:  add   r4, r4, #8
    add   r6, r6, #0x1000
    subs  r7, r7, #1
    bne   1b
    pop   {r4-r8, pc}

@ Sprites. They have no name: one is matched with last turn's by shape, picture and order. Pieces of one button move
@ together, so the last move found is tried first.
OAMS:
    push  {r4-r10, lr}
    ldr   r1, [r5, #COAM]
    mov   r0, #0x07000000
    bl    COPY2K
    ldr   r0, [r5, #OAMOK]
    mov   r1, #1
    str   r1, [r5, #OAMOK]
    and   r10, r10, r0
    ldr   r0, [r5, #CVEL]          @ no move known yet
    mov   r1, #0
    mov   r2, #256
1:  str   r1, [r0], #4
    subs  r2, r2, #1
    bne   1b
    str   r1, [r5, #RACE2]
    cmp   r10, #0
    beq   OAMSWAP
    mov   r0, #0
    bl    SPRITES
    mov   r0, #0x400
    bl    SPRITES
OAMSWAP:
    ldr   r0, [r5, #COAM]
    ldr   r1, [r5, #POAM]
    str   r0, [r5, #POAM]
    str   r1, [r5, #COAM]
    ldr   r0, [r5, #CVEL]
    ldr   r1, [r5, #PVEL]
    str   r0, [r5, #PVEL]
    str   r1, [r5, #CVEL]
    pop   {r4-r10, pc}

@ RENDER calls this right after the VBlank in the middle of a race's step: sprites and map of the race, half way.
@ Both are ready in memory, but the pictures of new sprites are copied to VRAM later, with the real ones. So here the
@ sprites are the ones already shown, moved half of the way to their next place (RACE2 = 1: SPRITES the other way round).
RACE2D:
    push  {r3-r11, lr}
    ldr   r0, =0x021759A0
    ldr   r0, [r0]
    ldr   r0, [r0, #0xC]           @ display: 3, 5 and 6 have no map nor marks; 4 (the rounds of the
    cmp   r0, #3                   @ computer's karts shown while nobody plays, as in battles) has them
    cmpne r0, #5
    cmpne r0, #6
    popeq {r3-r11, pc}
    ldr   r5, =DATA2
    ldr   r6, =0x0217B330          @ race display
    ldr   r6, [r6]
    ldr   r1, [r5, #COAM]
    add   r0, r6, #4
    bl    COPY1K
    ldr   r0, =0x408
    add   r0, r6, r0
    bl    COPY1K
    ldr   r10, [r5, #OAMOK]
    mov   r0, #1
    str   r0, [r5, #RACE2]
    ldr   r0, [r5, #CVEL]
    mov   r1, #0
    mov   r2, #256
1:  str   r1, [r0], #4
    subs  r2, r2, #1
    bne   1b
    bl    PANELS
    ldr   r0, [r6, #0x828]         @ 1-3: map of the course
    sub   r0, r0, #1
    cmp   r0, #3
    ldr   r7, [r5, #MAPOK]
    movcc r0, #1
    movcs r0, #0
    str   r0, [r5, #MAPOK]
    bcs   2f
    and   r7, r7, r10
    ldr   r8, =MAPREG
    add   r9, r6, #0x800
    add   r9, r9, #0x58
    mov   r0, r8
    bl    MAP
    add   r8, r8, #16
    add   r9, r9, #0x20
    mov   r0, r8
    bl    MAP
2:  ldr   r0, [r5, #COAM]          @ the other way round
    ldr   r1, [r5, #POAM]
    str   r0, [r5, #POAM]
    str   r1, [r5, #COAM]
    cmp   r10, #0
    beq   3f
    mov   r0, #0
    bl    SPRITES
    mov   r0, #0x400
    bl    SPRITES
3:  ldr   r0, [r5, #CVEL]
    ldr   r1, [r5, #PVEL]
    str   r0, [r5, #PVEL]
    str   r1, [r5, #CVEL]
    pop   {r3-r11, pc}

@ Panels that slide in after the finish: the results on the lower screen (display 4 and 5 of it) and, in a grand prix,
@ the bar on the upper one. The game works their places out again in the VBlank's work (0x020B0B8C); here they are known
@ from memory. Rounded as the sprites on them. r6 = race display.
PANELS:
    push  {r3, r4, r7-r9, lr}
    ldr   r4, [r6, #0x828]
    ldr   r0, [r5, #SLM]
    str   r4, [r5, #SLM]
    ldr   r8, [r5, #SLV]
    ldr   r1, =0x0217B3C0
    ldr   r1, [r1]
    cmp   r1, #0
    beq   1f
    ldr   r7, [r1, #0xA0]
    str   r7, [r5, #SLV]
    cmp   r0, r4
    bne   1f
    cmp   r7, #0x100
    bge   1f
    cmp   r8, #0x100
    bgt   1f
    add   r2, r7, r8
    add   r3, r2, #1
    asr   r3, r3, #1
    rsb   r3, r3, #0
    ldr   r1, =0x1FF
    ldr   r12, =0x04001018
    and   r3, r3, r1
    cmp   r4, #4
    streq r3, [r12]
    streq r3, [r12, #4]
    cmp   r4, #5
    bne   1f
    str   r3, [r12, #4]
    and   r2, r1, r2, asr #1
    str   r2, [r12]
1:  ldr   r9, [r5, #TOPM]
    mov   r0, #0
    str   r0, [r5, #TOPM]
    ldr   r0, =0x021759A0
    ldr   r0, [r0]
    ldr   r0, [r0, #8]
    cmp   r0, #0                   @ grand prix
    ldreq r0, [r6, #0x84C]
    cmpeq r0, #1
    popne {r3, r4, r7-r9, pc}
    str   r0, [r5, #TOPM]
    ldr   r12, =0x020C5DB0
    blx   r12
    mov   r3, r0
    sub   sp, sp, #8
    mov   r0, #20
    str   r0, [sp]
    mov   r0, #1
    mvn   r1, #0x3F
    mov   r2, #0
    ldr   r12, =0x020AE4C1        @ (Thumb)
    blx   r12
    add   sp, sp, #8
    ldr   r1, [r5, #TOPV]
    str   r0, [r5, #TOPV]
    cmp   r9, #0
    addne r0, r0, r1
    lslne r0, r0, #15
    ldrne r1, =0x1FF0000
    andne r0, r0, r1
    ldrne r1, =0x0400001C
    strne r0, [r1]
    pop   {r3, r4, r7-r9, pc}

COPY1K:                            @ r0 -> r1. Changes r0-r3, r7-r9, r12
    mov   r12, #64
1:  ldmia r0!, {r2, r3, r7, r8}
    stmia r1!, {r2, r3, r7, r8}
    subs  r12, r12, #1
    bne   1b
    bx    lr

@ One layer of the map: r9 = matrix, centers; r8 = its last registers (4 words), r7 = they count. The game's function
@ (0x0214A428) works out the new ones into memory.
MAP:
    push  {r4-r6, r10, r11, lr}
    ldmia r8, {r4-r6, r10}         @ last ones
    ldr   r0, [r9, #0x18]
    ldr   r1, [r9, #0x1C]
    push  {r0, r1}
    mov   r0, r8
    mov   r1, r9
    ldr   r2, [r9, #0x10]
    ldr   r3, [r9, #0x14]
    ldr   r12, =0x0214A428
    blx   r12
    add   sp, sp, #8
    cmp   r7, #0
    popeq {r4-r6, r10, r11, pc}
    ldr   r11, =0x04001020
    ldr   r0, =MAPREG
    cmp   r8, r0
    addne r11, r11, #0x10
    ldr   r0, [r8, #8]             @ places: 8 bits of fraction. More than 32 pixels in a step: a jump
    sub   r1, r0, r6
    add   r2, r1, #0x2000
    cmp   r2, #0x4000
    popcs {r4-r6, r10, r11, pc}
    sub   r6, r0, r1, asr #1
    ldr   r0, [r8, #12]
    sub   r1, r0, r10
    add   r2, r1, #0x2000
    cmp   r2, #0x4000
    popcs {r4-r6, r10, r11, pc}
    sub   r10, r0, r1, asr #1
    ldr   r0, [r8]
    mov   r1, r4
    bl    HALVES
    str   r0, [r11]
    ldr   r0, [r8, #4]
    mov   r1, r5
    bl    HALVES
    str   r0, [r11, #4]
    str   r6, [r11, #8]
    str   r10, [r11, #12]
    pop   {r4-r6, r10, r11, pc}

@ r0 = average of two pairs of signed halves. Changes r1-r3.
HALVES:
    asr   r2, r0, #16
    add   r2, r2, r1, asr #16
    asr   r2, r2, #1
    lsl   r0, r0, #16
    lsl   r1, r1, #16
    asr   r0, r0, #16
    add   r0, r0, r1, asr #16
    asr   r0, r0, #1
    lsl   r0, r0, #16
    lsr   r0, r0, #16
    orr   r0, r0, r2, lsl #16
    bx    lr

@ One screen (r0 = 0 or 0x400). r4 = this turn's, r5 = DATA2, r6 = number, r7 = last turn's, r8 = last match,
@ r9 = last move (x << 16 | y & 0xFFFF), r10 = display, r11 = last move counts.
SPRITES:
    push  {r4-r11, lr}
    ldr   r4, [r5, #COAM]
    add   r4, r4, r0
    ldr   r7, [r5, #POAM]
    add   r7, r7, r0
    add   r10, r0, #0x07000000
    lsr   r1, r0, #1
    str   r1, [r5, #VOFF]
    ldr   r1, =USED
    mov   r2, #0
    mov   r3, #32
1:  str   r2, [r1], #4
    subs  r3, r3, #1
    bne   1b
    mov   r6, #0
    mvn   r8, #0
    mov   r9, #0
    mov   r11, #0
sprite:
    ldrh  r0, [r4]
    and   r1, r0, #0x300
    cmp   r1, #0x200
    beq   none
    and   r1, r0, #0xFF
    cmp   r1, #192
    beq   none
    ldr   r1, [r5, #RACE2]
    cmp   r1, #0
    ldrne r1, [r5, #VOFF]
    cmpne r1, #0
    beq   order
    push  {r8}                     @ race, lower screen: marks and digits come and go, so the nearest, up to 8 pixels
    mvn   r8, #0
    mov   r1, #9
    str   r1, [r5, #STAND]
    mov   r0, #0
2:  bl    TRY
    bne   3f
    asrs  r1, r2, #16
    rsbmi r1, r1, #0
    lsl   r12, r2, #16
    asrs  r12, r12, #16
    rsbmi r12, r12, #0
    cmp   r1, r12
    movlt r1, r12
    ldr   r12, [r5, #STAND]
    cmp   r1, r12
    strlt r1, [r5, #STAND]
    movlt r8, r0
    cmp   r1, #0
    beq   4f
3:  add   r0, r0, #1
    cmp   r0, #128
    bne   2b
4:  mov   r0, r8
    pop   {r8}
    cmp   r0, #0
    blt   1f
    bl    TRY
    b     found
1:  ldrh  r1, [r4, #4]             @ the trail and the clock's digits are never slid
    lsl   r1, r1, #22
    lsr   r1, r1, #22
    cmp   r1, #0x7D
    beq   none
    sub   r1, r1, #0xC0
    cmp   r1, #10
    blo   none
order:
    add   r0, r8, #1               @ the one after the last match
    bl    TRY
    bne   1f
    cmp   r2, r9
    cmpne r2, #0
    beq   found
    bl    OLDVEL                   @ it was already moving like this
    beq   1f
    sub   r1, r3, r2
    movs  r1, r1, asr #16
    rsbmi r1, r1, #0
    cmp   r1, #12
    bgt   1f
    sub   r1, r3, r2
    lsl   r1, r1, #16
    movs  r1, r1, asr #16
    rsbmi r1, r1, #0
    cmp   r1, #12
    ble   found
1:  mvn   r12, #0                  @ any that moved like the last one; else one that stands here
    str   r12, [r5, #STAND]
    mov   r0, #0
2:  bl    TRY
    bne   3f
    cmp   r2, r9
    beq   found
    cmp   r2, #0
    streq r0, [r5, #STAND]
3:  add   r0, r0, #1
    cmp   r0, #128
    bne   2b
    ldr   r0, [r5, #STAND]
    cmp   r0, #0
    movge r2, #0
    bge   found
    add   r0, r8, #1               @ the next one, or the one with the same number, if near
    bl    TRY
    bleq  NEAR
    beq   found
    mov   r0, r6
    bl    TRY
    bleq  NEAR
    beq   found
    cmp   r11, #0                  @ new at the edge of something that moves: it comes from outside
    beq   none
    ldrh  r0, [r4, #2]
    lsl   r0, r0, #23
    asr   r0, r0, #23
    sub   r0, r0, r9, asr #16
    ldrh  r1, [r4]
    and   r1, r1, #0xFF
    cmp   r1, #192
    subgt r1, r1, #256
    lsl   r2, r9, #16
    sub   r1, r1, r2, asr #16
    cmp   r0, #248
    bge   1f
    cmp   r0, #-8
    ble   1f
    cmp   r1, #184
    bge   1f
    cmp   r1, #-8
    bgt   none
1:  mov   r2, r9
    mvn   r0, #0
    b     moved
none:
    mov   r9, #0
    mov   r11, #0
    b     done
found:
    ldr   r1, [r5, #RACE2]         @ race, lower screen: only panels go further, straight
    cmp   r1, #0
    ldrne r1, [r5, #VOFF]
    cmpne r1, #0
    beq   1f
    lsls  r1, r2, #16
    movsne r1, r2, asr #16
    beq   1f
    bl    TINY
    bgt   none
1:  ldr   r1, =USED
    mov   r3, #1
    strb  r3, [r1, r0]
    mov   r8, r0
    cmp   r2, r9
    mov   r9, r2
    beq   moved                    @ as the last one: counts if that did
    mov   r11, #1
    bl    SMALL
    beq   moved
    bl    OLDVEL                   @ a jump, unless it was already going that way
    moveq r11, #0
    beq   moved
    eor   r1, r3, r2
    movs  r12, r2, asr #16
    beq   1f
    tst   r1, #0x80000000
    movne r11, #0
    b     moved
1:  tst   r1, #0x8000
    movne r11, #0
moved:                             @ r2 = move, r0 = last turn's number or -1
    ldr   r1, [r5, #CVEL]
    ldr   r3, [r5, #VOFF]
    add   r1, r1, r3
    ldr   r3, [r5, #RACE2]         @ kept by the number it will have in the next turn
    cmp   r3, #0
    streq r2, [r1, r6, lsl #2]
    beq   1f
    cmp   r0, #0
    strge r2, [r1, r0, lsl #2]
1:
    cmp   r11, #0
    beq   done
    push  {r0}
    ldrh  r0, [r4, #2]
    asr   r1, r2, #17
    sub   r1, r0, r1
    bic   r0, r0, #0xFF
    bic   r0, r0, #0x100
    lsl   r1, r1, #23
    orr   r0, r0, r1, lsr #23
    strh  r0, [r10, #2]
    ldrh  r0, [r4]
    lsl   r1, r2, #16
    asr   r1, r1, #17
    sub   r1, r0, r1
    and   r1, r1, #0xFF
    bic   r0, r0, #0xFF
    orr   r0, r0, r1
    strh  r0, [r10]
    pop   {r0}
    tst   r0, #0x100000            @ -1
    bleq  TURN
done:
    add   r4, r4, #8
    add   r10, r10, #8
    add   r6, r6, #1
    cmp   r6, #128
    bne   sprite
    pop   {r4-r11, pc}

@ Can last turn's r0 be this sprite? eq: yes, r2 = its move. Keeps r0; changes r1-r3, r12.
TRY:
    cmp   r0, #128
    bhs   no
    ldr   r1, =USED
    ldrb  r1, [r1, r0]
    cmp   r1, #0
    bxne  lr
    add   r3, r7, r0, lsl #3
    ldrh  r1, [r3, #4]
    ldrh  r2, [r4, #4]
    cmp   r1, r2
    bxne  lr
    ldrh  r1, [r3]
    ldrh  r2, [r4]
    eor   r12, r1, r2
    lsrs  r12, r12, #8
    bxne  lr
    and   r12, r1, #0xFF
    cmp   r12, #192
    beq   no
    sub   r12, r2, r1
    lsl   r12, r12, #24
    asr   r12, r12, #24            @ y
    tst   r2, #0x100
    ldrh  r1, [r3, #2]
    ldrh  r2, [r4, #2]
    eor   r3, r1, r2
    bicne r3, r3, #0x3E00          @ turned ones keep their table's number there
    lsrs  r3, r3, #9
    bxne  lr
    sub   r2, r2, r1
    lsl   r2, r2, #23
    asr   r2, r2, #23
    lsl   r12, r12, #16
    lsl   r2, r2, #16
    orr   r2, r2, r12, lsr #16
    cmp   r0, r0
    bx    lr
no: cmp   r0, #-1
    cmneq r0, #2
    bx    lr

@ r3 = move of last turn's r0 a turn before. eq: none. Keeps r0, r2.
OLDVEL:
    ldr   r3, [r5, #PVEL]
    ldr   r1, [r5, #VOFF]
    add   r3, r3, r1
    ldr   r1, [r5, #RACE2]
    cmp   r1, #0
    ldreq r3, [r3, r0, lsl #2]
    ldrne r3, [r3, r6, lsl #2]
    cmp   r3, #0
    bx    lr

@ eq: the move r2 is within 64 (NEAR) 18 (SMALL) or 8 (TINY) on both axes. Keeps r0, r2.
NEAR:
    mov   r12, #64
    b     1f
TINY:
    mov   r12, #8
    b     1f
SMALL:
    mov   r12, #18
1:  asrs  r1, r2, #16
    rsbmi r1, r1, #0
    cmp   r1, r12
    bgt   2f
    lsl   r1, r2, #16
    asrs  r1, r1, #16
    rsbmi r1, r1, #0
    cmp   r1, r12
    bgt   2f
    cmp   r0, r0
2:  bx    lr

@ Size and turn: the average of the tables of both (r0 = last turn's number), where it keeps the same side.
TURN:
    push  {r4, r6, lr}
    ldrh  r1, [r4]
    tst   r1, #0x100
    popeq {r4, r6, pc}
    add   r3, r7, r0, lsl #3
    ldrh  r2, [r3, #2]
    ldrh  r1, [r4, #2]
    and   r1, r1, #0x3E00
    and   r2, r2, #0x3E00
    sub   r4, r4, r6, lsl #3
    sub   r6, r10, r6, lsl #3
    add   r4, r4, r1, lsr #4
    add   r6, r6, r1, lsr #4
    add   r3, r7, r2, lsr #4
    mov   r12, #4
1:  ldrsh r1, [r4, #6]
    ldrsh r2, [r3, #6]
    teq   r1, r2
    bmi   2f
    add   r1, r1, r2
    asr   r1, r1, #1
    strh  r1, [r6, #6]
2:  add   r4, r4, #8
    add   r3, r3, #8
    add   r6, r6, #8
    subs  r12, r12, #1
    bne   1b
    pop   {r4, r6, pc}

@ EVY1-3: starts of the functions that set the brightness of a background (0x54 cannot be read back):
@ 0x0214A348 (r1), 0x0214A390 (5th argument), 0x0214A3E8 (r2). r0 = 0x04000050 or 0x04001050.
EVY1:
    mov   r12, r1
    push  {lr}
    bl    EVYSET
    pop   {lr}
    cmp   r1, #0
    ldr   pc, =0x0214A34C
EVY2:
    ldr   r12, [sp, #4]
    push  {lr}
    bl    EVYSET
    pop   {lr}
    stmdb sp!, {lr}
    ldr   pc, =0x0214A394
EVY3:
    mov   r12, r2
    push  {lr}
    bl    EVYSET
    pop   {lr}
    cmp   r2, #0
    ldr   pc, =0x0214A3EC
EVYSET:
    push  {r1}
    cmp   r12, #0
    rsbmi r12, r12, #0
    ldr   r1, =SHADOW + 0x44
    tst   r0, #0x1000
    addne r1, r1, #0x48
    strh  r12, [r1]
    pop   {r1}
    bx    lr
    .ltorg

@ ---- the 3D of a turn, written down

@ In place of `str r6, [r1]` at 0x01FF9128 (r1 = FIFO): a command word. Keeps every register but r12.
FIRST:
    ldr   r12, =DATA2
    push  {r0}
    ldr   r0, [r12, #WP]
    str   r6, [r0], #4
    str   r0, [r12, #WP]
    pop   {r0}
    bx    lr

@ In place of 0x0214D044 (words r0, FIFO r1, bytes r2).
COPYW:
    ldr   r12, =0x04000400
    cmp   r1, r12
    bne   3f
    ldr   r12, =DATA2
    push  {r4, r5}
    ldr   r3, [r12, #WP]
    ldr   r4, [r12, #CUR]
    sub   r4, r3, r4
    add   r4, r4, r2
    ldr   r5, =MAXW * 4 - 64
    cmp   r4, r5
    pop   {r4, r5}
    bhi   2f
    add   r2, r2, r0
1:  cmp   r0, r2
    ldrlt r1, [r0], #4
    strlt r1, [r3], #4
    blt   1b
    str   r3, [r12, #WP]
    bx    lr
2:  push  {r0-r2, lr}              @ too much (never seen): this turn goes on as the original
    bl    RECSTOP
    pop   {r0-r2, lr}
3:  add   r12, r0, r2
4:  cmp   r0, r12
    ldrlt r2, [r0], #4
    strlt r2, [r1]
    blt   4b
    bx    lr

@ In place of the call at 0x01FF9190 (a long display list: r5 = address, r4 = bytes, sent by DMA).
BIG:
    push  {lr}
    ldr   r12, =0x01FF9234
    blx   r12
    ldr   r12, =DATA
    ldr   r0, [r12, #REC]
    cmp   r0, #0
    popeq {pc}
    pop   {r0}
    ldr   r12, =DATA2
    ldr   r3, [r12, #WP]
    mov   r0, #DLMARK
    lsr   r1, r4, #2
    stmia r3!, {r0}
    str   r5, [r3], #4
    str   r1, [r3], #4
    str   r3, [r12, #WP]
    add   sp, sp, #4
    pop   {r4, r5, pc}

@ r0 = words, r2 = how many, r1 = FIFO. Changes r0, r2, r3, r12. Blocks of 24 words, each when the FIFO is less
@ than half full: a fast ARM9 that keeps writing to a full one loses commands in the emulator.
SENDW:
    push  {r4-r9}
1:  ldr   r3, [r1, #0x200]
    tst   r3, #0x02000000
    beq   1b
    subs  r2, r2, #24
    bmi   2f
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    ldmia r0!, {r3-r9, r12}
    stmia r1, {r3-r9, r12}
    b     1b
2:  add   r2, r2, #24
3:  subs  r2, r2, #1
    ldrpl r3, [r0], #4
    strpl r3, [r1]
    bpl   3b
    pop   {r4-r9}
    bx    lr

STREAM_REAL:
    push  {r4-r9, lr}
    ldr   r6, [r5, #CUR]
    ldr   r7, [r5, #WEND]
    ldr   r1, =0x04000400
    mov   r8, r6                   @ start of what is not sent yet
1:  cmp   r6, r7
    bcs   2f
    ldr   r0, [r6], #4
    cmp   r0, #DLMARK
    bne   1b
    mov   r0, r8
    sub   r2, r6, r8
    lsr   r2, r2, #2
    sub   r2, r2, #1
    bl    SENDW
    ldr   r0, [r6], #4
    ldr   r2, [r6], #4
    bl    SENDW
    mov   r8, r6
    b     1b
2:  mov   r0, r8
    subs  r2, r7, r8
    lsr   r2, r2, #2
    blne  SENDW
    pop   {r4-r9, pc}

@ Half way from the last turn's: while the commands are the same, matrices and vertices are the average of both.
@ From the first difference on, the current ones.
@ r5 = next word, r6 = end, r7 = the same place in the last turn's (0 = none), r8 = end there, r11 = FIFO.
STREAM_HALF:
    push  {r4-r11, lr}
    ldr   r6, [r5, #WEND]
    ldr   r7, [r5, #PREV]
    ldr   r8, [r5, #PEND]
    ldr   r0, [r5, #POK]
    cmp   r0, #0
    moveq r7, #0
    ldr   r5, [r5, #CUR]
    ldr   r11, =0x04000400
words:
    cmp   r5, r6
    popcs {r4-r11, pc}
    cmp   r7, #0
    beq   1f
    cmp   r7, r8
    movcs r7, #0
1:  ldr   r2, [r5], #4
    cmp   r2, #DLMARK
    beq   list
    cmp   r7, #0
    beq   2f
    ldr   r0, [r7], #4
    cmp   r0, r2
    movne r7, #0
2:  str   r2, [r11]
command:                           @ r2 = commands left in the word
    ands  r3, r2, #0xFF
    beq   nextc
    ldr   r0, =ARGS
    cmp   r3, #0x73
    ldrbcc r3, [r0, r3]
    movcs r3, #0
    and   r12, r3, #0x3F           @ parameters
    cmp   r7, #0
    beq   copy
    ands  r3, r3, #0xC0
    beq   copyp
    cmp   r3, #0x80
    push  {r2}
    beq   points
    bhi   mat
    bl    AVGWORDS
    b     3f
mat:
    bl    MATRIX
    b     3f
points:
    bl    POINT
3:  pop   {r2}
    b     nextc
copyp:
    add   r7, r7, r12, lsl #2
copy:
    subs  r12, r12, #1
    ldrpl r0, [r5], #4
    strpl r0, [r11]
    bpl   copy
nextc:
    lsrs  r2, r2, #8
    bne   command
    b     words
list:
    cmp   r7, #0
    beq   1f
    ldr   r0, [r7], #12
    cmp   r0, r2
    movne r7, #0
1:  ldmia r5!, {r0, r2}
    mov   r1, r11
    bl    SENDW
    b     words

@ r12 words, average of both. A place (3 words, the last ones of a 4x3 matrix) more than 64 away did not move there.
AVGWORDS:
    cmp   r12, #0
    bxeq  lr
    cmp   r12, #3
    cmpne r12, #12
    bne   1f
    push  {r2, r3}
    add   r3, r12, #-3
    lsl   r3, r3, #2
2:  ldr   r0, [r5, r3]
    ldr   r1, [r7, r3]
    subs  r0, r0, r1
    rsbmi r0, r0, #0
    cmp   r0, #0x40000
    bcs   far
    add   r3, r3, #4
    cmp   r3, r12, lsl #2
    bne   2b
    pop   {r2, r3}
1:  ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    sub   r1, r0, r1
    sub   r0, r0, r1, asr #1
    str   r0, [r11]
    subs  r12, r12, #1
    bne   1b
    bx    lr
far:
    pop   {r2, r3}
    add   r7, r7, r12, lsl #2
1:  ldr   r0, [r5], #4
    str   r0, [r11]
    subs  r12, r12, #1
    bne   1b
    bx    lr

@ A matrix of r12 words (16: 4x4, 12: 4x3, 9: 3x3). If one of its axes turned more than 60 degrees or changed its
@ length a lot, the average would be squashed: then the axes are the current ones.
MATRIX:
    push  {r2-r4, r6, r8-r10, lr}
    mov   r10, r12
    cmp   r12, #16
    moveq r9, #4                   @ words per row
    movne r9, #3
    mov   r8, #0                   @ row
1:  mul   r0, r8, r9
    add   r1, r5, r0, lsl #2
    add   r2, r7, r0, lsl #2
    push  {r5, r7, r8-r10}
    ldmia r1, {r3, r4, r5}
    ldmia r2, {r6, r7, r8}
    smull r0, r9, r3, r6           @ a.b
    smlal r0, r9, r4, r7
    smlal r0, r9, r5, r8
    lsl   r9, r9, #18              @ all three in units of 2^14 (1.0 is 1024)
    orr   r9, r9, r0, lsr #14
    smull r0, r10, r3, r3          @ a.a
    smlal r0, r10, r4, r4
    smlal r0, r10, r5, r5
    lsl   r10, r10, #18
    orr   r10, r10, r0, lsr #14
    smull r0, r12, r6, r6          @ b.b
    smlal r0, r12, r7, r7
    smlal r0, r12, r8, r8
    lsl   r12, r12, #18
    orr   r12, r12, r0, lsr #14
    cmp   r10, r12
    movcc r10, r12
    cmp   r10, r9, lsl #1          @ max(a.a, b.b) > 2 a.b
    pop   {r5, r7, r8-r10}
    bgt   turned
    add   r8, r8, #1
    cmp   r8, #3
    bne   1b
    mov   r12, r10
    bl    AVGWORDS
    pop   {r2-r4, r6, r8-r10, pc}
turned:
    cmp   r10, #12                 @ 4x3: the place is still the average
    moveq r12, #9
    movne r12, r10
    add   r7, r7, r12, lsl #2
2:  ldr   r0, [r5], #4
    str   r0, [r11]
    subs  r12, r12, #1
    bne   2b
    cmp   r10, #12
    moveq r12, #3
    bleq  AVGWORDS
    pop   {r2-r4, r6, r8-r10, pc}

@ Vertices: r12 words of two signed halves each.
POINT:
    push  {r2, r3, lr}
1:  ldr   r0, [r5], #4
    ldr   r1, [r7], #4
    asr   r2, r0, #16
    sub   r3, r2, r1, asr #16
    sub   r2, r2, r3, asr #1
    lsl   r0, r0, #16
    lsl   r1, r1, #16
    asr   r0, r0, #16
    sub   r3, r0, r1, asr #16
    sub   r0, r0, r3, asr #1
    lsl   r0, r0, #16
    lsr   r0, r0, #16
    orr   r0, r0, r2, lsl #16
    str   r0, [r11]
    subs  r12, r12, #1
    bne   1b
    pop   {r2, r3, pc}
    .ltorg

@ Per command: parameters, and how to go half way: +0x40 average, +0x80 two halves (vertices), +0xC0 matrix.
ARGS:
    .byte 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,1,1,1,0,0xD0,0xCC,0xD0,0xCC,0xC9,0x43,0x43,0,0,0
    .byte 1,1,1,0x82,1,0x81,0x81,0x81,1,1,1,1,0,0,0,0
    .byte 1,1,1,1,32,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    .byte 3,2,1,0
    .align 2
