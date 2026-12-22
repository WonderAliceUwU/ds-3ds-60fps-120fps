@ Pokemon Platinum (US), 120 fps (F = 4 only): jumps, uneven walks (bicycle) and walks on the spot that cross a
@ change of rate: a character lands from a hop, or the player brakes, when an event has already begun. Without
@ this they went on F times too slowly. Walks convert themselves (field120.s, walk).
@ Built at 0x023DF6A0 by notes/build_codes.py. FLAG 0x023DF0F0, STEP 0x023DF0F3 (gate120.s).
@ Each action's data keeps the FLAG it started with in a field the game writes and never reads. The hooks sit
@ at the entry of the function that does one step of the action (returns 1 when it is over):
@  - started at 120, now 30: F steps in one, stopping at the end,
@  - started at 30, now 120: one step when STEP % F = 0.
@ Entry hooks (ldr r3,[pc,#0] + bx r3 + literal). r0 map object (data at +0xF8), r1 kept for the uneven walk.
    b     jumpup                @ 6A0: 0x02065EA0
    b     spotup                @ 6A4: 0x02065C98
    b     unevenup              @ 6A8: 0x02066560
@ MovementAction_InitWalkOnSpot, site 0x02065C76 (was adds r1,r6,#1 + strh r1,[r0,#2]): F times as many steps.
spot:                           @ 6AC
    add   r1, r6, #1
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, lsl #SH
    strh  r1, [r0, #2]
    strh  r12, [r0]
    bx    lr

jumpup:
    ldrb  r2, [r0, #0x106]      @ data +0xE
    adr   r3, jumporig
    b     run
spotup:
    ldrb  r2, [r0, #0xF8]       @ data +0
    adr   r3, spotorig
    b     run
unevenup:
    ldrb  r2, [r0, #0xFA]       @ data +2 (SH or 0)
    adr   r3, unevenorig

@ run(r0, r1 arguments, r2 started at 120, r3 the original step)
run:
    ldr   r12, litFlag
    ldrb  r12, [r12]
    cmp   r12, #0
    bne   2f
    cmp   r2, #0
    bxeq  r3                    @ 30 all along
    stmfd sp!, {r4, r5, r6, r7, r8, lr}
    mov   r4, r0
    mov   r5, r1
    mov   r6, r3
    mov   r7, #F
1:  mov   r0, r4
    mov   r1, r5
    mov   lr, pc
    bx    r6
    cmp   r0, #0
    bne   3f
    subs  r7, r7, #1
    bne   1b
3:  ldmfd sp!, {r4, r5, r6, r7, r8, lr}
    bx    lr
2:  cmp   r2, #0
    bxne  r3                    @ 120 all along
    ldr   r12, litFlag
    ldrb  r12, [r12, #3]
    tst   r12, #F-1
    bxeq  r3
    mov   r0, #0
    bx    lr

@ The replaced instructions: push, sub sp, r5 = r0 (r4 = r0, r6 = r1) and the call r0 = r0 + 0xF8.
jumporig:
    stmfd sp!, {r3, r4, r5, lr}
    sub   sp, sp, #0x18
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, litJump
    bx    r12
spotorig:
    stmfd sp!, {r4, lr}
    mov   r4, r0
    add   r0, r0, #0xF8
    ldr   r12, litSpot
    bx    r12
unevenorig:
    stmfd sp!, {r4, r5, r6, lr}
    mov   r5, r0
    mov   r6, r1
    add   r0, r0, #0xF8
    ldr   r12, litUneven
    bx    r12
litFlag:   .word 0x023DF0F0
litJump:   .word 0x02065EAB
litSpot:   .word 0x02065CA1
litUneven: .word 0x0206656B
