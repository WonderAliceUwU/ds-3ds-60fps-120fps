@ Pokemon Platinum (US), 120 fps (F = 4 only): the special moves used only in late places (MovementAction ids
@ 0x69-0x98: walks and jumps along any axis), a small hop (0x65) and going up and down in the air (0x43, 0x44). Built at 0x023DFD60 by notes/build_codes.py.
@ Entry hooks (ldr r3,[pc,#0] + bx r3 + literal), r0 = map object, its action data at +0xF8. The last one is a blx.
    b     walk                  @ +0: 0x020668EC
    b     jump                  @ +4: 0x02067068
    b     hop                   @ +8: 0x02066764
    b     rise                  @ +C
@ jump, one step (0x02067068): not cut in parts, one original step when STEP % F = 0.
@ data: steps left, axes, speed... (nothing free to mark where it started, and nothing to convert this way)
jump:
    ldr   r12, litFlag
    ldrb  r1, [r12]
    cmp   r1, #0
    ldrneb r1, [r12, #3]
    tst   r1, #F-1
    movne r0, #0
    bxne  lr
    stmfd sp!, {r4, r5, r6, r7, lr}     @ the replaced instructions, and the call r0 = r0 + 0xF8
    sub   sp, sp, #0x24
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, litJump
    bx    r12
@ hop, one step (0x02066764): the same.
hop:
    ldr   r12, litFlag
    ldrb  r1, [r12]
    cmp   r1, #0
    ldrneb r1, [r12, #3]
    tst   r1, #F-1
    movne r0, #0
    bxne  lr
    stmfd sp!, {r4, r5, lr}
    sub   sp, sp, #12
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, litHop
    bx    r12
@ walk, one step (0x020668EC): data = steps left (word), distance of a step (x, y, z). At 120 a quarter of the
@ distance each time. The quarters done are kept in the high half of the steps left, so a change of rate in the
@ middle needs nothing else: at 30 the quarters that are left are done in one go.
walk:
    stmfd sp!, {r3, r4, r5, lr} @ as the original: its end (litEnd) takes them back
    sub   sp, sp, #12
    mov   r5, r0
    add   r4, r0, #0xF8
    ldrh  r2, [r4, #2]          @ quarters done
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, #1
    rsbeq r1, r2, #F
    mov   r12, #8
1:  add   r3, r4, r12
    ldr   r3, [r3, #4]
    mul   r0, r3, r1
    mov   r0, r0, asr #SH
    str   r0, [sp, r12]
    subs  r12, r12, #4
    bge   1b
    ldrh  r3, [r4]
    add   r2, r2, r1
    cmp   r2, #F
    subge r3, r3, #1
    movge r2, #0
    orr   r3, r3, r2, lsl #16
    str   r3, [r4]
    mov   r0, r5
    mov   r1, sp
    ldr   r12, litMove
    mov   lr, pc
    bx    r12
    add   sp, sp, #12
    ldr   r0, [r4]
    ldr   r12, litEnd
    cmp   r0, #0
    bxle  r12
    mov   r0, #0
    ldmfd sp!, {r3, r4, r5, lr}
    bx    lr
@ Up and down, sites 0x02066368 and 0x020663DC (was ldr r1,[r4] + ldr r0,[r4,#4], height and its change per step):
@ they end at a height, not after a number of steps.
rise:
    ldr   r1, [r4]
    ldr   r12, litFlag
    ldr   r0, [r4, #4]
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r0, r0, asr #SH
    bx    lr
litFlag:  .word 0x023DF0F0
litJump:  .word 0x02067073
litHop:   .word 0x0206676F
litMove:  .word 0x02064271      @ position += vector
litEnd:   .word 0x0206690D      @ end of the action (r5 = object)
