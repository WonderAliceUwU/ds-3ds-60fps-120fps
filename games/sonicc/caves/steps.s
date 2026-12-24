.thumb
@ Sonic Chronicles (USA) at 120 fps: things that count steps instead of time only move on in the steps that the
@ original would have done too (REAL, 0x023DBF00, see clock.s).
.equ REAL, 0x023DBF00

@ Victory sequence: battle state 12 of 0x0203C644 is a list of moments in steps (35, 39, 43 ... 60).
@ hook 0x0203C790: ldr r0,[r4,r0] / cmp r0,#0 -> bl WIN. Half step: straight to the end of the switch.
WIN:
    ldr r1, =REAL
    ldr r1, [r1]
    cmp r1, #0
    beq 1f
    ldr r0, [r4, r0]
    cmp r0, #0
    bx lr
1:  ldr r0, =0x0203CC81
    bx r0

@ End of the same function: a countdown in steps before the battle's closing curtain.
@ hook 0x0203CC80: ldr r0,=0x1548 / ldr r0,[r4,r0] -> bl DOWN
DOWN:
    ldr r0, =REAL
    ldr r0, [r0]
    cmp r0, #0
    beq 1f
    ldr r0, =0x1548
    ldr r0, [r4, r0]
    bx lr
1:  ldr r0, =0x0203CCA9
    bx r0

@ Title menu, 0x0209B8E4: waits of 40, 60, 200 and 650 steps.
@ hook 0x0209B8E8: adds r5,r0,#0 / adds r1,r5,#0 -> bl TITLE
TITLE:
    ldr r1, =REAL
    ldr r1, [r1]
    cmp r1, #0
    beq 1f
    movs r5, r0
    movs r1, r0
    bx lr
1:  add sp, #0x50
    pop {r4, r5, r6, pc}

@ Fades to and from black (menus, screens), 0x020C3CFC: 16 levels, one per step. The DS has no level in between.
@ hook 0x020C3D00: adds r4,r0,#0 / ldr r0,[r4,#0x1c] -> bl FADE
FADE:
    ldr r1, =REAL
    ldr r1, [r1]
    cmp r1, #0
    beq 1f
    movs r4, r0
    ldr r0, [r4, #0x1c]
    bx lr
1:  add sp, #0x14
    pop {r4, r5, pc}
