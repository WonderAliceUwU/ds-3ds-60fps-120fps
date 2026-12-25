@ Pokemon SoulSilver (US), 120 fps: movement actions, waits and the camera's height in the free overworld. The same as
@ Platinum's field120.s, cross120.s and wall120.s (functions found by signature, games/soulsilver/notes/sigfind.py).
@ Linked with the C caves. F = 4 steps for one of the original. FLAG 0x023DF0F0: not 0 while the steps are cut. T.step
@ (first word of T, scene3d.c) counts steps. Two ways of keeping the original speed:
@  - motion: distance / F for F times as many steps,
@  - waits: the original numbers, counted when T.step % F = 0. Nothing to round, and a change of rate changes nothing.
@ A movement action that crosses a change of rate (an event begins) does F steps in one at 30, or one in F at 120.
    .syntax unified
    .arm
    .equ F, 4
    .equ SH, 2
    .global WALK, DELAY, NPCWAIT, NPCSPIN, JUMP, JUMPH, JUMPY, UNINIT, UNSTEP, SPOT, JUMPUP, SPOTUP, UNEVENUP, RISE, HOP, AXES, COUNT8, COUNT21, CAMERAY, FXSTEP

@ Z set: this step counts (30 steps a second, or T.step % F = 0). Uses r12.
count:
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    bxeq  lr
    ldr   r12, =T
    ldr   r12, [r12]
    tst   r12, #F-1
    bx    lr

@ Walks: one step 0x02062514, site 0x0206251E (was ldr r1,[r4,#4] + ldr r2,[r4,#8]). Data r4: +2 steps left, +4 direction,
@ +8 distance a step. It starts with the original numbers and is cut here; the upper half of the direction, always 0, marks it.
WALK:
    ldrh  r1, [r4, #4]
    ldr   r2, [r4, #8]
    ldrh  r3, [r4, #6]          @ not 0: cut
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    ldrh  r0, [r4, #2]
    cmp   r12, #0
    beq   2f
    cmp   r3, #0
    bxne  lr
    mov   r2, r2, asr #SH       @ 30 -> 120
    str   r2, [r4, #8]
    mov   r0, r0, lsl #SH
    strh  r0, [r4, #2]
    strh  r12, [r4, #6]
    bx    lr
2:  cmp   r3, #0
    bxeq  lr
    cmp   r0, #F                @ a cut walk at 30: min(F, steps left) steps
    movgt r0, #F
    mul   r2, r0, r2
    ldrh  r3, [r4, #2]
    sub   r3, r3, r0
    add   r3, r3, #1            @ (the original takes the last one off)
    strh  r3, [r4, #2]
    bx    lr

@ Movement action Delay, one step, site 0x02062D7A (was subs r1,#1 + str r1,[r0])
DELAY:
    mov   r3, lr
    bl    count
    subeq r1, r1, #1
    str   r1, [r0]
    bx    r3
@ Wandering and looking around characters, sites 0x0206146C, 0x0206136A (was subs r1,#1 + strh r1,[r4,#2])
NPCWAIT:
    mov   r3, lr
    bl    count
    subeq r1, r1, #1
    strh  r1, [r4, #2]
    bx    r3
@ Characters that turn round and round, site 0x02061796 (was adds r0,#1 + str r0,[r4,#4])
NPCSPIN:
    mov   r3, lr
    bl    count
    addeq r0, r0, #1
    str   r0, [r4, #4]
    bx    r3
@ Walk on the spot, init site 0x020627C2 (was adds r1,r6,#1 + strh r1,[r0,#2]). +0 (written, never read): cut.
SPOT:
    add   r1, r6, #1
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, lsl #SH
    strh  r1, [r0, #2]
    strh  r12, [r0]
    bx    lr
@ Jumps (ledges, hops): init 0x02062958, site 0x02062968 (was strb r4,[r0,#0xc] + str r6,[r0]; r6 distance a step, r7 steps)
JUMP:
    strb  r4, [r0, #0xC]
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r6, r6, asr #SH
    movne r7, r7, lsl #SH
    str   r6, [r0]
    bx    lr
@ ... height clock, site 0x0206297C (was ldrh r1,[r2,#0x18] + strh r1,[r0,#8]), between a cmp and its bne: keep the flags.
@ +0xE (written, never read): cut.
JUMPH:
    mrs   r3, cpsr
    ldrh  r1, [r2, #0x18]
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r1, r1, lsr #SH
    strh  r1, [r0, #8]
    strb  r12, [r0, #0xE]
    msr   cpsr_f, r3
    bx    lr
@ ... height itself, site 0x02062A44 (was lsrs r0,#0xe + ldr r0,[r2,r0]; clock at r4+0xA): between two entries of its table
JUMPY:
    mov   r0, r0, lsr #14
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    ldreq r0, [r2, r0]
    bxeq  lr
    add   r12, r0, #4
    cmp   r12, #60
    movgt r12, #60
    ldr   r12, [r2, r12]
    ldr   r0, [r2, r0]
    sub   r12, r12, r0
    ldrb  r3, [r4, #0xA]        @ fraction of the clock
    mul   r3, r12, r3
    add   r0, r0, r3, asr #8
    bx    lr
@ Walks with a table of uneven distances (bicycle): init site 0x02062FC0 (was strh r7,[r0,#4] + adds r0,r5,#0, r7 steps).
@ +2 (written, never read): cut.
UNINIT:
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r12, #SH
    strh  r12, [r0, #2]
    mov   r3, r7, lsl r12
    strh  r3, [r0, #4]
    mov   r0, r5
    bx    lr
@ ... one step, site 0x02063000 (was lsls r2,#2 + ldr r2,[r6,r2])
UNSTEP:
    ldrh  r3, [r4, #2]
    mov   r2, r2, asr r3
    ldr   r2, [r6, r2, lsl #2]
    mov   r2, r2, asr r3
    bx    lr

@ One step of an action, entry hooks (ldr r3,[pc,#0] + bx r3 + literal), r0 = character, its data at +0xF8:
JUMPUP:                         @ 0x020629CC
    ldrb  r2, [r0, #0x106]
    adr   r3, jumporig
    b     run
SPOTUP:                         @ 0x020627E4
    ldrb  r2, [r0, #0xF8]
    adr   r3, spotorig
    b     run
UNEVENUP:                       @ 0x02062FEC
    ldrb  r2, [r0, #0xFA]
    adr   r3, unevenorig
@ run(r0, r1 arguments, r2 cut, r3 the original step)
run:
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    bne   2f
    cmp   r2, #0
    bxeq  r3                    @ 30 all along
    push  {r4, r5, r6, r7, r8, lr}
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
3:  pop   {r4, r5, r6, r7, r8, lr}
    bx    lr
2:  cmp   r2, #0
    bxne  r3                    @ 120 all along
    b     onein4
@ The original step (r3) in one step of F
onein4:
    ldr   r12, =T
    ldr   r12, [r12]
    tst   r12, #F-1
    bxeq  r3
    mov   r0, #0
    bx    lr
only:
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    bxeq  r3
    b     onein4
HOP:                            @ 0x020631F0: a small hop
    adr   r3, hoporig
    b     only
AXES:                           @ 0x02063424: long jumps along any axis
    adr   r3, axesorig
    b     only
COUNT8:                         @ 0x02063170: a wait of 8 steps
    adr   r3, countorig
    b     only
COUNT21:                        @ 0x02063290: a wait of 21 steps
    adr   r3, count21orig
    b     only
@ The replaced instructions and the call r0 = r0 + 0xF8:
jumporig:
    push  {r3, r4, r5, lr}
    sub   sp, sp, #0x18
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x020629D7
    bx    r12
spotorig:
    push  {r4, lr}
    mov   r4, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x020627ED
    bx    r12
unevenorig:
    push  {r4, r5, r6, lr}
    mov   r5, r0
    mov   r6, r1
    add   r0, r0, #0xF8
    ldr   r12, =0x02062FF7
    bx    r12
hoporig:
    push  {r4, r5, lr}
    sub   sp, sp, #12
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x020631FB
    bx    r12
axesorig:
    push  {r4, r5, r6, r7, lr}
    sub   sp, sp, #20
    mov   r5, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x0206342F
    bx    r12
countorig:
    push  {r4, lr}
    mov   r4, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x02063179
    bx    r12
count21orig:
    push  {r4, lr}
    mov   r4, r0
    add   r0, r0, #0xF8
    ldr   r12, =0x02063299
    bx    r12
@ Going up and down in the air, sites 0x02062E10 and 0x02062E84 (was ldr r1,[r4] + ldr r0,[r4,#4]: height, change a step).
@ They end at a height, not after a number of steps.
RISE:
    ldr   r1, [r4]
    ldr   r12, =0x023DF0F0
    ldr   r0, [r4, #4]
    ldrb  r12, [r12]
    cmp   r12, #0
    movne r0, r0, asr #SH
    bx    lr
    .ltorg

@ Camera 0x02022FA4 (r0 camera, r1 its target's movement in this step, r2 out: the camera's own): x and z at once, y through a
@ ring of the last steps. Run once per original step with the y of F steps added up, and its output given out in F parts
@ (the last takes the rest): the same delay, no height is lost. Entry hook, r3.
CAMERAY:
    ldr   r3, [r0, #0x64]
    cmp   r3, #0
    beq   camorig
    push  {r4, r5, r6, r7, r8, lr}
    mov   r4, r0
    mov   r5, r1
    mov   r6, r2
    ldr   r7, =camvars          @ PEND y in, REM y still to give out, LEFT parts, PART, two vectors
    ldr   r8, [r7]
    ldr   r3, [r5, #4]
    add   r8, r8, r3
    str   r8, [r7]
    ldr   r12, =0x023DF0F0
    ldrb  r12, [r12]
    cmp   r12, #0
    beq   camslow
    bl    count
    bne   1f
    bl    camring
    ldr   r1, [r7, #4]
    add   r0, r0, r1
    str   r0, [r7, #4]
    mov   r1, #F
    str   r1, [r7, #8]
1:  ldr   r0, [r7, #4]
    ldr   r1, [r7, #8]
    mov   r2, r0
    cmp   r1, #4
    moveq r2, r0, asr #2
    cmp   r1, #3
    ldreq r2, [r7, #0xC]
    cmp   r1, #2
    ldreq r2, [r7, #0xC]
    str   r2, [r7, #0xC]
    sub   r0, r0, r2
    str   r0, [r7, #4]
    cmp   r1, #0
    subgt r1, r1, #1
    str   r1, [r7, #8]
    b     camout
camslow:
    bl    camring
    ldr   r2, [r7, #4]
    add   r2, r2, r0
    mov   r1, #0
    str   r1, [r7, #4]
    str   r1, [r7, #8]
camout:
    ldr   r0, [r5]
    ldr   r1, [r5, #8]
    str   r0, [r6]
    str   r2, [r6, #4]
    str   r1, [r6, #8]
    pop   {r4, r5, r6, r7, r8, lr}
    bx    lr
camring:                        @ the original with (0, PEND, 0): r0 = its y
    push  {r3, lr}
    mov   r0, #0
    ldr   r1, [r7]
    str   r0, [r7]
    str   r0, [r7, #0x10]
    str   r1, [r7, #0x14]
    str   r0, [r7, #0x18]
    mov   r0, r4
    add   r1, r7, #0x10
    add   r2, r7, #0x1C
    bl    camorig
    ldr   r0, [r7, #0x20]
    pop   {r3, lr}
    bx    lr
camorig:                        @ push {r3-r7,lr}, adds r6,r0,#0, ldr r7,[r6,#0x64], adds r5,r1,#0
    push  {r3, r4, r5, r6, r7, lr}
    mov   r6, r0
    ldr   r7, [r6, #0x64]
    mov   r5, r1
    ldr   r12, =0x02022FAD
    bx    r12

@ One step of a field effect, site 0x02068D26 in 0x02068D18 (was ldr r2,[r4] + blx r2): r0 effect, r1 its data, r4 -> function
FXSTEP:
    ldr   r2, [r4]
    ldr   r3, =world_effect
    bx    r3
    .ltorg
    .bss
    .align 2
camvars: .space 40
