@ Spider-Man 3: counters that advance once per original step.
@
@ The game keeps some 35 small counters that go +-1 per step without asking for the interval: stuns, the enemy
@ health bar, the mission countdown, the blink of the player, boss aim, web segments, messages... Each site
@ is the add or sub of one of them, called with the condition the instruction had. The step that counts is
@ phase 0, the one the game clock (clock.s) advances in.
@ Every register but the result and every flag survive (sites test flags set before the count), except in
@ the *_flags pair, which leave the flags of `subs`.
.macro once name, op, rd, rs
\name:
    push  {r12}
    getph r12
    sub   r12, r12, #1          @ bit 31 only in phase 0
    \op   \rd, \rs, r12, lsr #31
    pop   {r12}
    bx    lr
.endm
    once inc_r0, add, r0, r0
    once inc_r1, add, r1, r1
    once inc_r0_r2, add, r0, r2
    once inc_r1_r0, add, r1, r0
    once inc_r2_r1, add, r2, r1
    once inc_r2, add, r2, r2
    once dec_r0, sub, r0, r0
    once dec_r1, sub, r1, r1

@ `subs`. The count reaches 0 in a step that counts, so "it is 0 now" is seen once.
dec_r0_flags:
    getph r12
    sub   r12, r12, #1
    sub   r0, r0, r12, lsr #31
    cmp   r0, #0
    bx    lr
dec_r1_flags:
    getph r12
    sub   r12, r12, #1
    sub   r1, r1, r12, lsr #31
    cmp   r1, #0
    bx    lr

@ --- Site 0x0204D584 (was `mov r2, #1`): what the world adds to the mission time each step. The time on the
@ screen, the save's play time and the best times are steps / [world+0x20] (30): original steps.
step_r2:
    mov   r2, #0
    b     inc_r2

@ --- Site 0x0204F65C (was `subeq r0, lr, #1`, called with bleq): mission countdown, one second less when
@ its step counter [r4+0x1568] is a multiple of 30. The counter stands still for n steps: count one.
countdown_second:
    ldr   r0, [r4, #0xa8]
    b     dec_r0

@ --- Site 0x0206C234 (was `ldr r1, [r4, #0x3c4]`): an event at "counter == value", once.
event_step:
    ldr   r1, [r4, #0x3c4]
    getph r12
    cmp   r12, #0
    mvnne r1, #0
    bx    lr

@ --- Site 0x02050D90 (was `subs r0, r0, #0xa`, then `movmi r0, #0`): object stun, time factor -10 a step.
@ (The same ramp of the characters is in hang_gate, mover.s.)
stun_ramp:
    getph r12
    cmp   r12, #0
    subeq r0, r0, #0xa
    cmp   r0, #0
    bx    lr

@ --- Site 0x02078D44 (was `add r1, r0, #0x2d`): the end step of an action, on the object's step counter
@ [obj+0x134] >> 2. That one keeps counting game steps (its other users divide by the interval).
action_end:
    push  {r2, r3}
    getsh r2
    mov   r3, #0x2d
    add   r1, r0, r3, lsl r2
    pop   {r2, r3}
    bx    lr

@ --- Site 0x0203F994 (was `sub r1, r1, r0`): camera zoom ramp, r0 per original step. r0 >> SH per step,
@ and what that leaves in phase 0.
zoom_ramp:
    push  {r2, r3}
    getsh r2
    ldr   r12, =MASKV
    ldr   r12, [r12]
    getph r3
    cmp   r3, #0
    asr   r2, r0, r2
    subne r1, r1, r2
    mlaeq r1, r2, r12, r1
    subeq r1, r1, r0
    pop   {r2, r3}
    bx    lr

@ --- Site 0x0209CEFC (whole function: +1 to 0x02137244): the step count of 2D sprite animations and
@ script waits.
sprite_clock:
    getph r0
    cmp   r0, #0
    bxne  lr
    ldr   r0, =0x0213723C
    ldr   r1, [r0, #8]
    add   r1, r1, #1
    str   r1, [r0, #8]
    bx    lr
    .ltorg
