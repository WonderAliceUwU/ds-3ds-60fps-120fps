@ The picture in between in the minigames. They have their own main loop (0x02023480) and draw into copies of the sprites
@ and of the layers' places, which their VBlank work puts on screen. A step takes few lines, so once it is done:
@
@   VBlank S            S+1                              S+2
@   | step, half way    | the real sprites and places    | next step
@
@ BUF2, at the end of the main heap's last free block: +0 KEY and its own address; places of the last step (16 words),
@ sprites of the last step (PREVOAM: two screens, 0x400 each); then those of this step (REALPL, REALOAM), while the
@ ones half way are shown; KEY.

.equ KEY, 0x31323048
.equ PLACE, 0x0208B598        @ 16 words: x and y of the layers of both screens
.equ REALPL, 0x880
.equ BUF2SIZE, 0x1100

@ MGWAIT: site 0x020234F8 (blx), was `blx 0x020058C0`: waits for the VBlank at the end of a step.
MGWAIT:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    ldreq r1, =0x020887FC         @ wireless
    ldrbeq r1, [r1]
    cmpeq r1, #0
    ldreq r1, =0x0208B5F8         @ 3D on both screens: each has its own every other step, and shows the last one kept as
    ldrbeq r1, [r1]               @ an image in the others. There is nothing to put half way in it
    cmpeq r1, #0
    beq   1f
    mov   r1, #1
    cmp   r0, #2
    streq r1, [r5]
    mov   r0, #0
    str   r0, [r4, #HZ]
    str   r0, [r4, #MGBUSY]
    b     mgwait1
1:  str   r0, [r5]                @ in every step: a saved state does not bring it back
    ldr   r6, =0x027FFC3C
    ldr   r11, [r4, #HZ]
    mov   r0, #1
    str   r0, [r4, #HZ]
    ldr   r7, [r6]                @ (the ARM7 counts them, a little after the ARM9 wakes up: not read then)
    ldr   r1, [r4, #SV]
    sub   r8, r7, r1              @ VBlanks that this step has taken
    cmn   r8, #1                  @ a step can be so short that the ARM7 has not counted its first one yet
    addeq r7, r7, #1
    moveq r8, #0
    mov   r0, #0
    str   r0, [r4, #MGBUSY]
    bl    MGBUF
    cmp   r0, #0
    beq   mglate
    mov   r9, r0
    cmp   r11, #0
    cmpne r1, #0                  @ it holds the last step's
    beq   mgnote
    cmp   r8, #0
    bne   mgnote
    ldr   r0, =0x04000006         @ and there is time
    ldrh  r0, [r0]
    sub   r0, r0, #150
    cmp   r0, #42
    blo   mgnote
    bl    MGHALF
    bl    mgwait2
    mov   r0, #1
    str   r0, [r4, #SHOWN]
    add   r0, r9, #REALPL
    ldr   r1, =PLACE
    mov   r2, #64
    bl    COPY
    ldr   r3, =0x0208B604
    ldmia r3, {r1, r10}
    mov   r2, #0x400
    bl    COPY
    mov   r1, r10
    mov   r2, #0x400
    bl    COPY
    add   r7, r7, #1
mgnote:                           @ this step's are the last ones for the next
    ldr   r0, =PLACE
    add   r1, r9, #8
    mov   r2, #64
    bl    COPY
    ldr   r3, =0x0208B604
    ldmia r3, {r0, r10}
    mov   r2, #0x400
    bl    COPY
    mov   r0, r10
    mov   r2, #0x400
    bl    COPY
mglate:
    add   r8, r8, #2              @ a step lasts an even number of VBlanks
    bic   r8, r8, #1
    ldr   r1, [r4, #SV]
    add   r8, r8, r1
    str   r8, [r4, #SV]
    cmp   r11, #0
    moveq r8, r7
    subs  r8, r8, r7
    addeq r8, r7, #1
    streq r8, [r4, #SV]
    cmp   r8, #2
    bleq  mgwait2
    bl    mgwait2
    mov   r0, #0
    str   r0, [r4, #SHOWN]
    mov   r0, #2                  @ the first VBlank of the next step, if it comes before its end, shows nothing new
    str   r0, [r4, #MGBUSY]
    pop   {r4-r11, pc}
mgwait1:
    pop   {r4-r11, lr}
    ldr   pc, =0x020058C0
mgwait2:
    ldr   pc, =0x020058C0

@ MGVBL: site 0x02023C78 (Thumb: bx pc, nop, ARM b), the start of the VBlank's work: push {r4, lr} and the test of the
@ game's object. During a step the original has none, but there can be one at 120 Hz: what is half done would show.
MGVBL:
    push  {r4, lr}
    ldr   r0, =DATA
    ldr   r1, [r0, #MGBUSY]
    subs  r1, r1, #1
    strpl r1, [r0, #MGBUSY]
    popgt {r4, pc}
    ldr   r0, =0x0208B5E4
    ldr   r0, [r0]
    ldr   r1, =0x02023C81
    cmp   r0, #0
    bx    r1

@ MGBUF: r0 the buffer or 0, r1 not 0 if it holds the last step's.
MGBUF:
    ldr   r0, =0x0208FE90
    ldr   r0, [r0]
    cmp   r0, #0
    ldrne r0, [r0, #0x28]
    cmpne r0, #0
    bxeq  lr
    ldr   r1, [r0, #4]
    add   r2, r0, #16
    add   r3, r2, r1
    bic   r3, r3, #31
    subs  r1, r1, #BUF2SIZE
    subs  r1, r1, #0x2000
    movle r0, #0
    bxle  lr
    sub   r0, r3, #BUF2SIZE
    ldr   r2, =KEY
    ldmia r0, {r1, r12}
    cmp   r1, r2
    cmpeq r12, r0
    ldreq r1, [r3, #-4]
    cmpeq r1, r2
    movne r1, #0
    stmia r0, {r2}
    str   r0, [r0, #4]
    str   r2, [r3, #-4]
    bx    lr

@ MGHALF: r9 the buffer. Keeps the real sprites and places and leaves the ones half way in the game's.
MGHALF:
    push  {r4-r11, lr}
    ldr   r0, =PLACE
    add   r1, r9, #REALPL
    mov   r2, #64
    bl    COPY
    ldr   r3, =0x0208B604
    ldmia r3, {r0, r10}
    mov   r2, #0x400
    bl    COPY
    mov   r0, r10
    mov   r2, #0x400
    bl    COPY
    ldr   r5, =PLACE
    add   r6, r9, #8
    mov   r7, #16
1:  ldr   r0, [r5]                @ they go around at 512
    ldr   r1, [r6], #4
    sub   r1, r0, r1
    mov   r1, r1, lsl #23
    mov   r1, r1, asr #23
    add   r2, r1, #64
    cmp   r2, #128
    subls r0, r0, r1, asr #1
    strh  r0, [r5], #4
    subs  r7, r7, #1
    bne   1b
    ldr   r5, =0x0208B604
    ldmia r5, {r10, r11}
    add   r9, r9, #PREVOAM
    bl    MGOAM
    mov   r10, r11
    add   r9, r9, #0x400
    bl    MGOAM
    pop   {r4-r11, pc}

@ MGRESET: site 0x02005188, was `bl 0x020666A8`: the game starts again (to and from the minigames), at 60 Hz.
MGRESET:
    ldr   r1, =0x04FFFA80
    ldr   r2, [r1]
    cmp   r2, #2
    moveq r2, #1
    streq r2, [r1]
    ldr   pc, =0x020666A8
    .ltorg
