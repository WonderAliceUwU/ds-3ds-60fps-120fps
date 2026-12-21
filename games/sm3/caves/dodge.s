@ Spider-Man 3: dodge wind-up (player state 480). The move object is created once the counter [player+0x2DC]
@ reaches 3 steps. Site 0x02076F50 (was `cmp r0, #3`, then `lt` leaves): 3 original steps.
@ The move's acceleration ([0x020CC668] * interval) goes through accel_* (interval.s).
dodge_windup:
    getsh r1
    mov   r2, #3
    cmp   r0, r2, lsl r1
    bx    lr
    .ltorg
