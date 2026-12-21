@ Spider-Man 3: variable jump height, start of the hold boost.
@ Patch site: 0x0206E36C (was `ldr r1, [r7, #0x2c4]`), followed by `cmp r0, r1` and a `bge` that skips the
@ boost, in the boost function 0x0206E340.
@ While X is held, vy -= [obj+0x324] * interval once per step, while the object's step counter r0 is below
@ limit = c0 + [obj+0x320] / interval (c0 = counter at takeoff, set at 0x0206FB74). In the original the
@ first boost lands one whole original step (n game steps) after takeoff. Unscaled it would land one
@ game step after it and every jump would get part of a boost extra (+15-30 % height at 60).
@ So also require counter >= c0 + n.
@ In: r0 = counter, r7 = obj. Out: r1 = limit, and r0 = limit too when it is too early (the caller then
@ skips the boost). Uses r2, r3, r12.
@ The original gives a whole step's boost at once, the patch 1/n of it in each of n steps: on average the
@ speed would lag by (n - 1) / 2 of those parts and the jump end 4 % (60) or 6 % (120) lower. The first part
@ carries that much more and the last one that much less: weight 2 (halves), first n + 1, last 3 - n.
.equ BOOSTW, VARS + 0x14
boost_window:
    ldr   r1, [r7, #0x2c4]          @ limit
    ldr   r12, [r7, #0x320]         @ boost duration in ticks
    getsh r2
    cmp   r2, #0
    bxeq  lr
    sub   r3, r2, #1
    sub   r12, r1, r12, lsl r3      @ c0
    mov   r3, #1
    lsl   r3, r3, r2                @ n
    add   r12, r12, r3
    cmp   r0, r12
    movlt r0, r1
    bxlt  lr
    mov   r2, #2
    addeq r2, r3, #1
    sub   r12, r1, #1
    cmp   r0, r12
    rsbeq r2, r3, #3
    ldr   r12, =BOOSTW
    str   r2, [r12]
    bx    lr
@ Site 0x0206E3A8 (was `mul r2, r1, r2`, r2 = interval): r2 = this step's boost, r1 = boost per tick.
boost_amount:
    getsh r3
    cmp   r3, #0
    muleq r2, r1, r2
    bxeq  lr
    ldr   r2, =BOOSTW
    ldr   r2, [r2]
    mul   r2, r1, r2
    asr   r2, r2, r3
    bx    lr
@ Site 0x0206E3B8 (was `mov r0, r7`): X released inside the window, reached once. Take back what the first
@ part carried in advance, unless this would have been the first.
boost_release:
    mov   r0, r7
    getsh r3
    cmp   r3, #0
    bxeq  lr
    mov   r2, #1
    lsl   r2, r2, r3                @ n
    ldr   r1, =BOOSTW
    ldr   r1, [r1]
    sub   r1, r1, #1
    cmp   r1, r2
    bxeq  lr
    sub   r2, r2, #1
    ldr   r1, [r7, #0x324]
    mul   r2, r1, r2
    asr   r2, r2, r3
    ldr   r1, [r7, #0xb0]
    ldr   r3, [r1, #0x28]           @ vertical speed, up is negative
    add   r3, r3, r2
    str   r3, [r1, #0x28]
    bx    lr
    .ltorg
