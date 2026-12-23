@ Spider-Man 3: smooth web lines and held things.
@
@ A web line (object of the constructor 0x02088B64) is drawn between two ends, +0x1E4 and +0x1FC, set
@ every step with 0x02088F8C and 0x02088FE0. While it hangs from a hand both are attachment points of the
@ hero's animation: his position plus an offset from a table with one entry per animation frame, 30 a
@ second. He moves every step, so at 60 and 120 the line went along with him and was put back at each new
@ frame, the far end by 15 pixels and more: a saw. The offsets are read by 0x01FFC37C(out, object, point, index).
@
@ Sites (were `bl 0x01FFC37C`): the ends of the hand lines, the generic getter 0x020732B4 (hand of the
@ web pulls, enemy held in the hands) and the hero hanging from his own line (0x02078B08). The point goes
@ from the entry of this frame to the next one by the quarters of the animation time, [animation + 0x18].
@ At whole frames it is the original one. The line has always been ahead of the hand on the screen, whose pose
@ comes from the card later: 2 frames at 30, 1.5 at 60, 1.25 at 120, now the same in every step.
.equ POINT,  0x01FFC37C
.equ POINTS, 0x0205A2F4         @ (data, point, -1, frame): the table entry, first word = how many points
web_point:
    mov   r12, #1
    b     1f
hand_point:                     @ where the point also moves somebody: never past the last frame
    mov   r12, #0
1:  push  {r4, r5, r6, r7, r8, r9, r10, r11, r12, lr}
    sub   sp, sp, #8
    mov   r11, r12
    mov   r4, r0
    mov   r5, r1
    mov   r6, r2
    mov   r7, r3
    bl    POINT
    ldr   r8, [r5, #0x130]
    ldr   r9, [r8, #0x18]
    ands  r10, r9, #3           @ quarters of a frame
    beq   9f
    mov   r1, #1
    bl    web_has
    movgt r0, #4
    bgt   1f
    cmp   r11, #0
    beq   9f
    mvn   r1, #0                @ last frame with the point: go on as from the one before
    bl    web_has
    ble   9f
    mvn   r0, #3
    rsb   r10, r10, #0
1:  add   r0, r9, r0
    str   r0, [r8, #0x18]
    mov   r0, sp
    mov   r1, r5
    mov   r2, r6
    mov   r3, r7
    bl    POINT
    str   r9, [r8, #0x18]
    ldmia r4, {r0, r1}
    ldmia sp, {r2, r3}
    sub   r2, r2, r0
    mul   r2, r10, r2
    add   r0, r0, r2, asr #2
    sub   r3, r3, r1
    mul   r3, r10, r3
    add   r1, r1, r3, asr #2
    stmia r4, {r0, r1}
9:  add   sp, sp, #8
    pop   {r4, r5, r6, r7, r8, r9, r10, r11, r12, pc}

@ Flags gt if the frame r1 after the current one is in the animation and has point r6, index r7.
@ r8 = animation, r9 = its time.
web_has:
    push  {r4, lr}
    ldr   r2, [r8, #0x14]
    ldrh  r0, [r2, #4]          @ first frame
    ldrh  r2, [r2, #6]          @ last
    add   r3, r1, r9, asr #2
    cmp   r3, r2
    cmple r0, r3
    movgt r0, #0
    bgt   1f
    sub   r3, r3, r0
    ldr   r0, [r8, #0x24]
    ldr   r0, [r0]
    mov   r1, r6
    mvn   r2, #0
    bl    POINTS
    ldr   r0, [r0]
1:  cmp   r0, r7
    pop   {r4, pc}

@ Site 0x0207B110 (was `cmp r4, #0`, then `ble` = no line): r4 = hand points of this frame, r6 = hero, r5 = far
@ point. A new line waits for its far point (or an enemy to go to). At 60 and 120 the steps before it
@ exists are seen, and they drew a stub from the hand to the body that the original skips.
web_start:
    cmp   r4, #0
    bxle  lr
    ldr   r0, [r6, #0x44c]
    ldr   r1, [r6, #0x3c0]
    orrs  r0, r0, r1
    getsh r1
    cmpeq r1, #1                @ SH 0: as in the original
    movlt r0, #1
    cmp   r0, #0
    bne   1f
    push  {r6, r7, r8, r9, r10, lr}
    ldr   r8, [r6, #0x130]
    ldr   r9, [r8, #0x18]
    mov   r6, r5
    mov   r7, #0
    mov   r1, #0
    bl    web_has
    pop   {r6, r7, r8, r9, r10, lr}
    bx    lr
1:  cmp   r4, #0
    bx    lr

@ Site 0x020895F0 (was `mul r0, r2, r0`): angle of the wave along a flying line, 0x88 per count of
@ +0x214, which counts original steps (once.s): the part of the next one for the steps in between.
web_wave:
    mul   r0, r2, r0
    getsh r1
    getph r2
    add   r2, r2, r2, lsl #4    @ 0x88 = 17 * 8
    lsl   r2, r2, #3
    add   r0, r0, r2, lsr r1
    bx    lr
    .ltorg
