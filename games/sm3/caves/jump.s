@ Spider-Man 3: variable jump height, start of the hold boost. Base 0x023DFE00.
@ Patch site: 0x0206E36C "bl boost_window" (was `ldr r1, [r7, #0x2c4]`), followed by
@ `cmp r0, r1` and a `bge` that skips the boost, in the boost function 0x0206E340.
@ While X is held, vy -= [obj+0x324] * interval once per step, while the object's step counter r0 is below
@ limit = c0 + [obj+0x320] / interval (c0 = counter at takeoff, set at 0x0206FB74). In the original the
@ first boost lands one whole original step (F game steps) after takeoff. Unscaled it would land one
@ game step after it and every jump would get part of a boost extra (+15-30 % height at 60).
@ So also require counter >= c0 + F.
@ In: r0 = counter, r7 = obj. Out: r1 = limit, and r0 = limit too when it is too early (the caller then
@ skips the boost). Uses r12.
boost_window:
    ldr   r1, [r7, #0x2c4]          @ limit
    ldr   r12, [r7, #0x320]         @ boost duration
    sub   r12, r1, r12              @ c0
    add   r12, r12, #F
    cmp   r0, r12
    movlt r0, r1
    bx    lr
