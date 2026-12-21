@ Spider-Man 3: users of the limiter interval (getter 0x02048BA8), 142 calls.
@
@ The game scales itself by the interval: a duration of x ticks (1/60 s) is x / interval steps, a speed of
@ v per tick is v * interval per step, and some loops run `interval` times. That is right with interval 2
@ (original) and 1 (60). At 120 a step is half a tick, which the interval cannot say, and at every rate
@ the cases marked "clock" and "accel" were wrong. Each call site branches to the helper for its kind.

@ Duration in steps. Replaces `bl 0x0200D81C` (signed r0 / r1).
div_steps:
    getsh r2
    cmp   r2, #2
    lsleq r0, r0, #1
    bxeq  lr
    b     0x0200D81C
@ Duration compared with the game clock 0x02137224, which keeps counting original steps (clock.s): always
@ x / 2. With x / interval enemies waited twice as long between attacks at 60. Replaces the same `bl`, or
@ `bl 0x0200DA28` (unsigned).
div_clock:
    getsh r2
    cmp   r2, #0
    movne r1, #2
    b     0x0200D81C

@ The interval as animation frames per original step (animations keep their speed, anim.s). Replaces the
@ getter where it is subtracted from a frame number.
frames_step:
    getsh r0
    cmp   r0, #0
    movne r0, #2
    moveq r0, #1
    bx    lr

@ Loop of `interval` whole ticks whose body cannot be split: at 120 it runs in one of every two steps.
@ Replaces the getter.
ticks_whole:
    getsh r0
    cmp   r0, #2
    movne r0, #1
    bxne  lr
    getph r0
    and   r0, r0, #1
    bx    lr
    .ltorg

@ Camera smoothing: x += (target - x) * k, `interval` times per step (k of 4096). At 120 the loop runs once
@ with k' = 1 - sqrt(1 - k), so that two steps do what one tick did: k/2 + k^2/8 + k^3/16 + 5k^4/128.
@ Replaces the getter, returns 1. One entry per register that holds k.
.macro smooth k
smooth_\k:
    getsh r0
    cmp   r0, #2
    moveq r0, \k
    movne r0, #1
    bxne  lr
    push  {r1, lr}
    bl    half_k
    mov   \k, r0
    mov   r0, #1
    pop   {r1, pc}
.endm
smooth r4
smooth r5
smooth r6
smooth r8
half_k:                             @ r0 = k -> k'. Uses r1, r12
    push  {r2, r3}
    mov   r1, r0
    mul   r2, r1, r1                @ k^2 << 12
    lsr   r2, r2, #12
    mul   r3, r2, r1
    lsr   r3, r3, #12               @ k^3
    mul   r12, r2, r2
    lsr   r12, r12, #12             @ k^4
    lsl   r0, r1, #6                @ in 1/128
    add   r0, r0, r2, lsl #4
    add   r0, r0, r3, lsl #3
    add   r0, r0, r12, lsl #2
    add   r0, r0, r12
    add   r0, r0, #64
    lsr   r0, r0, #7
    pop   {r2, r3}
    bx    lr
    .ltorg

@ Speeds: v * interval per step. Replaces `mul rd, rm, rs` (rs = interval) by rd = rm * interval / (at 120) 2.
.macro speed name, rd, rm, rs
\name:
    mul   \rd, \rm, \rs
    push  {r12}
    getsh r12
    cmp   r12, #2
    asreq \rd, \rd, #1
    pop   {r12}
    bx    lr
.endm
speed speed_r1_r2_r3, r1, r2, r3    @ mul r1, r2, r3
speed speed_r2_r1_r2, r2, r1, r2    @ mul r2, r1, r2
speed speed_r0_r1_r0, r0, r1, r0    @ mul r0, r1, r0

@ Accelerations applied once per step to a speed per step: the game multiplies them by the interval, but
@ they need its square. Original a * 2 per step, so a * 2 / n^2. Dodge and camera look.
.macro accel name, rd, rm, rs
\name:
    push  {r12}
    getsh r12
    cmp   r12, #0
    muleq \rd, \rm, \rs
    lslne \rd, \rm, #1
    lslne r12, r12, #1
    asrne \rd, \rd, r12
    pop   {r12}
    bx    lr
.endm
accel accel_r1_r2_r3, r1, r2, r3    @ mul r1, r2, r3
accel accel_r1_r3_r0, r1, r3, r0    @ mul r1, r3, r0
    .ltorg
