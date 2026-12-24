.thumb
@ Sonic Chronicles (USA) at 120 fps: walking in the field.
@ Collisions work in blocks: a step of 8 ms can enter a wall a little, and the next one is put back, for ever (1.2
@ pixels of shaking against every wall). A step of 16 ms or more, as in the original, does not. So the character is
@ moved in REAL steps with the time of both halves, and the way is drawn in two parts: half now, the rest in the next.
@ hook 0x020348CC: adds r1,r6,#0 / (bl 0x02034B08) -> bl WALK ; 0x020348D0 -> adds r0,r5,#0 (twice). r0 = character, r6 = ms.
@ Data: 0x023DBF30 character with a part still to draw (0: none), +4 position given (x, y, z), +0x10 where it goes.
.equ DATA, 0x023DBF00
.equ PEND, 0x023DBF30
WALK:
    push {r4, r5, r7, lr}
    sub sp, #0xc
    movs r4, r0
    ldr r5, [r4, #0x34]       @ position object: +4 now, +0x10 before
    ldr r7, =PEND
    ldr r0, [r7]
    cmp r0, r4
    bne 2f
    movs r0, #0
    str r0, [r7]
    ldr r0, [r7, #4]          @ moved by something else meanwhile: forget the rest
    ldr r1, [r5, #4]
    cmp r0, r1
    bne 2f
    ldr r0, [r7, #8]
    ldr r1, [r5, #8]
    cmp r0, r1
    bne 2f
    movs r0, r5
    movs r1, r7
    adds r1, #0x10
    ldr r3, =0x0200D665       @ set the position
    bl  CALL3
2:  ldr r3, =DATA
    movs r1, r6
    ldr r0, [r3, #0x18]
    cmp r0, #2
    bne 8f                    @ not at 120 Hz: as always
    ldr r0, [r3]
    cmp r0, #0
    beq 9f                    @ half step: nothing else to do
    ldr r0, [r3, #0x14]
    cmp r0, #0
    bne 8f                    @ no half step before this one: as always
    ldr r0, =0x02109B90
    ldr r0, [r0]
    cmp r0, r6
    bne 3f
    ldr r1, [r3, #0x1c]       @ ms of the half step before
3:  adds r1, r1, r6
    ldr r0, [r5, #4]
    str r0, [sp]
    ldr r0, [r5, #8]
    str r0, [sp, #4]
    ldr r0, [r5, #0xc]
    str r0, [sp, #8]
    movs r0, r4
    ldr r3, =0x02034B09
    bl  CALL3
    ldr r0, [r5, #4]
    str r0, [r7, #0x10]
    ldr r1, [sp]
    subs r2, r0, r1
    asrs r3, r2, #17          @ more than 32 pixels: not a step
    adds r3, #1
    cmp r3, #1
    bhi 9f
    asrs r2, r2, #1
    adds r1, r1, r2
    str r1, [r7, #4]
    ldr r0, [r5, #8]
    str r0, [r7, #0x14]
    ldr r1, [sp, #4]
    subs r2, r0, r1
    asrs r3, r2, #17
    adds r3, #1
    cmp r3, #1
    bhi 9f
    asrs r2, r2, #1
    adds r1, r1, r2
    str r1, [r7, #8]
    ldr r0, [r5, #0xc]
    str r0, [r7, #0x18]
    ldr r1, [sp, #8]
    adds r1, r1, r0
    asrs r1, r1, #1
    str r1, [r7, #0xc]
    str r1, [r5, #0xc]
    ldr r0, [r7, #4]
    str r0, [r5, #4]
    ldr r0, [r7, #8]
    str r0, [r5, #8]
    str r4, [r7]
    b 9f
8:  movs r0, r4
    ldr r3, =0x02034B09
    bl  CALL3
9:  add sp, #0xc
    pop {r4, r5, r7, pc}
CALL3: bx r3
