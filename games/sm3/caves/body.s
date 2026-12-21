@ Spider-Man 3: the physics body at 120. 0x020933F8(body, pos) moves an object by `interval` ticks: per axis
@ (x at body+4, y at body+0x1C) the ramp 0x02087E18 takes the speed [+0xC] toward [+0x14] by [+0x10], then
@ pos += speed. Site 0x020933F8 (was `push {r3-sb, lr}`).
@ At 120 a step is half a tick: half the ramp and half the speed. Remainders are carried with G (the odd
@ half unit goes to one of the two steps), so nothing is lost to rounding. Moving with the speed after
@ the ramp, two half steps would fall 1/4 of a ramp step short of one tick, so that quarter is added:
@ positions are the original's at every tick.
body_step:
    getsh r2
    cmp   r2, #2
    beq   1f
    push  {r3, r4, r5, r6, r7, r8, r9, lr}
    b     0x020933FC
1:  push  {r4, r5, r6, r7, r8, lr}
    getph r6
    and   r6, r6, #1                @ half of the tick
    mov   r4, #2                    @ axes
    add   r0, r0, #4
2:  ldr   r2, [r0, #0xc]            @ speed
    ldr   r3, [r0, #0x10]           @ ramp per tick
    ldr   r5, [r0, #0x14]           @ target
    add   r3, r3, r6
    asr   r3, r3, #1
    mov   r7, r2
    cmp   r2, r5
    bge   3f
    add   r2, r2, r3
    cmp   r2, r5
    movgt r2, r5
    b     4f
3:  ble   4f
    sub   r2, r2, r3
    cmp   r2, r5
    movlt r2, r5
4:  str   r2, [r0, #0xc]
    sub   r7, r2, r7                @ what the ramp added
    add   r7, r7, r2, lsl #1        @ (speed + ramp / 2) / 2 = (2 speed + ramp) / 4
    add   r7, r7, #1
    add   r7, r7, r6
    ldr   r3, [r1]
    add   r3, r3, r7, asr #2
    str   r3, [r1], #4
    add   r0, r0, #0x18
    subs  r4, r4, #1
    bne   2b
    pop   {r4, r5, r6, r7, r8, pc}
    .ltorg
