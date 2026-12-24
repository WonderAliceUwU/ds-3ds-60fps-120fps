@ Pokemon Platinum (US), 120 fps (F = 4 only): second half of the gate, with the CPU load fallback. Reached from
@ gate120.s with r0 = 1 if the next step may run at 120, r4 = gSystem. Built at 0x023DED00 by notes/build_codes.py.
@ A step at 120 must fit in 1/120 s, or the game runs in slow motion: large cities do not fit with the ARM9 at x2.
@ HIST keeps which of the last 16 steps at 120 overran (gSystem.frameCounter != 0). 6 or more: the original 30
@ for WAIT x 8 steps, then 120 is tried again. WAIT starts at 8 (2 s) and doubles each time up to 128 (34 s), and
@ starts over after 255 steps at 120 without falling back.
@ At 30 the ARM9 may be slower than at 120 (automatic speed), so how long those steps take says nothing: hence
@ the new try. Bytes (not written by the codes): FLAG 0x023DF0F0, STEP +3, then +8 HIST (16 bits), +0xA LEFT
@ (16 bits, steps left at 30), +0xC WAIT, +0xD GOOD (steps at 120 since the last fallback). Uses r0-r3, r12.
load:
    ldr   r12, litFlag
    ldrb  r1, [r12]
    cmp   r1, #0
    beq   3f
    ldrb  r1, [r12, #0xD]       @ the step that ends ran at 120
    cmp   r1, #255
    addlt r1, r1, #1
    strb  r1, [r12, #0xD]
    ldr   r1, [r4, #0x30]       @ gSystem.frameCounter
    cmp   r1, #0
    movne r1, #1
    ldrh  r2, [r12, #8]
    orr   r1, r1, r2, lsl #1
    mov   r1, r1, lsl #16
    movs  r1, r1, lsr #16
    strh  r1, [r12, #8]
    mov   r2, #0
2:  subne r3, r1, #1            @ count the bits set
    andne r1, r1, r3
    addne r2, r2, #1
    cmpne r1, #0
    bne   2b
    cmp   r2, #6
    blt   3f
    ldrb  r1, [r12, #0xC]       @ fall back
    ldrb  r2, [r12, #0xD]
    cmp   r1, #0
    moveq r1, #8
    cmp   r2, #255
    moveq r1, #8
    mov   r2, r1, lsl #3
    strh  r2, [r12, #0xA]
    cmp   r1, #128
    movlt r1, r1, lsl #1
    strb  r1, [r12, #0xC]
    mov   r1, #0
    strh  r1, [r12, #8]
    strb  r1, [r12, #0xD]
3:  mov   r3, r0                @ the free overworld could run at 120
    ldrh  r1, [r12, #0xA]
    cmp   r1, #0
    subne r1, r1, #1
    strneh r1, [r12, #0xA]
    movne r0, #0
    strb  r0, [r12]
    stmfd sp!, {r0, lr}
    eor   r1, r3, r0            @ 1: it could, but stays at 30 (LEFT)
    ldr   r3, litGate           @ caves/menu.c: asks for 120 Hz (2) or 60 Hz (1), clock of the menus
    blx   r3
    ldmfd sp!, {r0, lr}
    ldr   r12, litFlag
    ldrb  r1, [r12, #3]
    add   r1, r1, #1
    strb  r1, [r12, #3]
    ldr   r1, [r4, #0x30]
    orr   r0, r0, r1
    b     0x023DF120            @ ovpatch (caves/overlay.s): returns cmp r0,#0 + bx lr
litFlag: .word 0x023DF0F0
litGate: .word GATE
