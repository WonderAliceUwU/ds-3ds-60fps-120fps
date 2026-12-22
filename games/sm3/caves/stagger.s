@ Spider-Man 3: the hero's stagger after a hit on the ground (logical state 0x32, started by 0x02070004).
@ The hit gives him an upward and a sideways speed. The state's update 0x0206EE18 runs after the movement of
@ the step and, if he is in the air, starts the fall 0x02070228, which sets the upward speed to 0. At 30 he has risen
@ for a whole step by then. At 60 he had for half of it and at 120 for a quarter, so he landed sooner and was pushed
@ 1394 and 970 units instead of 1726. The fall now waits for the n steps after the hit.
.equ STAGGER_G, VARS + 0x18     @ G of the hit

@ Site 0x020701FC (was `mov r0, r6`), end of 0x02070004.
stagger_start:
    ldr   r0, =G
    ldr   r0, [r0]
    ldr   r1, =STAGGER_G
    str   r0, [r1]
    mov   r0, r6
    bx    lr

@ Site 0x0206EF2C (was `cmp r0, #0`, then `popne` returns): r0 = on the ground.
stagger_air:
    cmp   r0, #0
    bxne  lr
    ldr   r1, =G
    ldr   r1, [r1]
    ldr   r2, =STAGGER_G
    ldr   r2, [r2]
    sub   r1, r1, r2            @ steps since the hit
    ldr   r2, =MASKV
    ldr   r2, [r2]              @ n - 1
    cmp   r1, r2
    movls r0, #1                @ too soon: as if on the ground
    cmp   r0, #0
    bx    lr
    .ltorg
