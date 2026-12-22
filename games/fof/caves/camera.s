@ Cameras, every pass (late update task).

@ CAMW (from TKM): weights of the follow camera 0x02052858. Each step it does
@   s = (K * movement + 1 * s) / 2          look-ahead
@   look = (target + 9 * look) / 10
@ With dt of P the weight of the old value becomes w * P / dt and the sum w * P / dt + 1: the camera then
@ keeps the original's distance behind a player who runs at a constant speed. The weights are constants
@ after the function; they are written only when dt changes.
CAMW: ldr r0, =DATA
    ldr   r1, [r0, #DT]
    ldr   r2, [r0, #CAMDT]
    cmp   r1, r2
    bxeq  lr
    str   r1, [r0, #CAMDT]
    adr   r2, CW
    ldr   r1, [r2, r1, lsl #2]    @ P / dt
    ldr   r3, =0x02052A4C
    add   r2, r1, #0x1000
    str   r2, [r3]
    str   r1, [r3, #0x08]
    add   r1, r1, r1, lsl #3
    add   r2, r1, #0x1000
    str   r2, [r3, #0x04]
    str   r1, [r3, #0x0C]
    bx    lr
CW: .word P * 0x1000, P * 0x1000, P * 0x1000 / 2, P * 0x1000 / 3, P * 0x1000 / 4, P * 0x1000 / 5, P * 0x1000 / 6
@ CAMK: K of the look-ahead, whose movement is now that of a pass: K * P / dt. Site 0x0205286E (Thumb blx),
@ was `blx 0x02097EC8` (length of a vector into [r0]).
CAMK: push {r4, lr}
    mov   r4, r0
    ldr   r12, =0x02097EC8
    blx   r12
    ldr   r0, [r4]
    bl    PERDT
    str   r0, [r4]
    pop   {r4, pc}

@ XT, XR: camera transition 0x020553D4. Each step: time += 1.0, then current += (target - current) * r with
@ r = time / duration.
@ XT: site 0x020553DE (Thumb blx), was `ldr r0,=0x1000` + `adds r1,r1,r0`.
@ XR: site 0x02055430 (Thumb blx), was `ldr r0,=0x040002A0` + `ldr r6,[r0]`: r6 = the ratio that, over the
@   passes of a tick, gives r: r * dt / (P - r * passes already done), with the DS divider like the game.
XT: push  {lr}
    mov   r0, #0x1000
    bl    EX
    add   r1, r1, r0
    pop   {pc}
XR: ldr   r0, =0x04000280
    ldr   r6, [r0, #0x20]
    cmp   r6, #0x1000
    movgt r6, #0x1000
    ldr   r3, =DATA
    ldr   r1, [r3, #ACCB]
    ldr   r2, [r3, #ACC]
    sub   r2, r2, r1
    mul   r3, r6, r1
    rsb   r3, r3, #P * 0x1000
    cmp   r3, #0
    movle r3, #1
    mul   r2, r6, r2
    mov   r2, r2, lsl #12
    str   r2, [r0, #0x10]
    mov   r1, #0
    str   r1, [r0, #0x14]
    str   r3, [r0, #0x18]
1:  ldrh  r1, [r0]
    tst   r1, #0x8000
    bne   1b
    ldr   r6, [r0, #0x20]
    bx    lr

@ SHK: camera shake, an index in a table, +1 per step. Site 0x02052B0C (Thumb blx), was `ldrh r0,[r0]` +
@ `adds r0,r0,#1`: +1 per tick.
SHK: ldrh r0, [r0]
    ldr   r12, =DATA
    ldr   r12, [r12, #TICK]
    add   r0, r0, r12
    bx    lr
@ STEPC: 64-bit counter of camera steps. Site 0x0205E4F8 (Thumb blx), was `movs r0,#1` + `adds r0,r2,r0`
@ (its carry is used next).
STEPC: ldr r12, =DATA
    ldr   r12, [r12, #TICK]
    adds  r0, r2, r12
    bx    lr
    .ltorg
