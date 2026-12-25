@ Where the game's code is left and joined again, for the game at 120 steps (steps.c). Addresses in notes/build_codes.py.
    .syntax unified
    .arm
    .text
    .global VB, STEP, PRESENT, DARK, WORLD, WALK, FORCE, HOPX, HOPY, LESS, MORE, TRAIL, UNTRAIL, LETTERS, SUMS, halt_until_tick

@ VB: the game's VBlank handler in the SDK's table (027E16A8).
VB: ldr   r1, =D
    ldr   r0, [r1, #4]             @ D.tick
    add   r0, r0, #1
    str   r0, [r1, #4]
    ldr   pc, =0x01FFF158

@ STEP: site 0200083C, was `bl 01FFE900` (r0 = 0x13: the logic of a step).
STEP:
    push  {r0, r1, r2, lr}
    bl    step
    pop   {r0, r1, r2, lr}
    ldr   pc, =0x01FFE900

@ PRESENT: first word of 020B57B8 (shows a step and waits), was `push {r4, r5, r6, lr}`.
PRESENT:
    push  {r4, r5, r6, lr}
    bl    present
    cmp   r0, #0
    popne {r4, r5, r6, pc}
    ldr   pc, =0x020B57BC

@ DARK: site 020B7DE4, was `bl 020C8F48`, in the function that darkens or fades the screen with a square (r8, r7: its left and
@ right ends). One as wide as the screen goes on 64 pixels at each side, for a wider view; at 4:3 that is outside.
DARK:
    cmp   r8, #0
    cmpeq r7, #256
    mvneq r8, #63
    addeq r7, r7, #64
    ldr   pc, =0x020C8F48

@ WORLD: site 02083C6C, was `bl 01FFBD58` (r0 = world, r1 = 0; the time since the last step is at sp + 44).
WORLD:
    ldr   r2, [sp, #44]
    b     world

@ WALK: sites 0204829C and 0204A678, were `mov r0, #0x44`: 1/60 for each step of 1/30. Half the time since the last step.
WALK:
    ldr   r0, =0x02170F18
    ldr   r0, [r0]
    ldr   r0, [r0, #0x20]
    lsr   r0, r0, #1
    cmp   r0, #0x44
    movhi r0, #0x44
    bx    lr

@ FORCE: 01FFB2A0, was `ldr r1, [r0, #0x54]`: what the forces (+54, +58) add to a particle in a step, force * dt * dt, into r5
@ and r4. The game rounds down twice; here once and to the nearest. r8 = dt; r9 = the particle (r6 + 32 r10).
FORCE:
    push  {lr}
    add   r9, r6, r10, lsl #5
    mul   lr, r8, r8
    ldr   r1, [r0, #0x54]
    ldr   r2, [r0, #0x58]
    smull r11, r5, r1, lr
    adds  r11, r11, #0x80000000
    adc   r5, r5, #0
    smull r11, r4, r2, lr
    adds  r11, r11, #0x80000000
    adc   r4, r4, #0
    pop   {lr}
    ldr   pc, =0x01FFB324

@ HOPX, HOPY: sites 0208577C and 02085654, were `str r0, [r6]` and `str r0, [r6, #4]`: a speed is given to a particle, and the
@ game moves it that much at once (r0 = last place + r2, the speed in a step). A push like a jump's then moved it 1/30 s:
@ here the other three quarters are added, to the last place too, so that the speed stays.
HOPX:
    ldr   r1, [r6]
    b     1f
HOPY:
    ldr   r1, [r6, #4]
1:  sub   r1, r0, r1               @ what the speed grows
    teq   r1, r2
    bmi   2f                       @ slower, or a turn that ends slower
    add   r3, r1, #0x220           @ under 1 unit/s: gravity undone, not a push
    cmp   r3, #0x440
    bhi   3f
2:  mov   r1, #0
3:  ldr   r3, =D
    ldr   r3, [r3]                 @ D.hz
    cmp   r3, #2
    movne r1, #0
    add   r1, r1, r1, lsl #1
    add   r0, r0, r1
    ldr   r3, =0x02085658          @ who called: the one for y returns here
    cmp   lr, r3
    ldreq r3, [r6, #12]
    ldrne r3, [r6, #8]
    add   r3, r3, r1
    streq r0, [r6, #4]
    streq r3, [r6, #12]
    strne r0, [r6]
    strne r3, [r6, #8]
    bx    lr

@ LESS, MORE: were `sub r0, r0, #1` (some `subne`) and `add r4, r0, #1`: timers in steps of 1/30, they go on in one step of
@ four (D.beat). Flags and every other register stay.
LESS:
    push  {r1}
    ldr   r1, =D
    ldr   r1, [r1, #12]
    sub   r0, r0, r1
    pop   {r1}
    bx    lr
MORE:
    ldr   r4, =D
    ldr   r4, [r4, #12]
    add   r4, r4, r0
    bx    lr

@ TRAIL, UNTRAIL: first words of 0208C798, was `push {r4, r5, lr}`, and 0208C740, was `push {r4, lr}`: a ribbon behind something
@ gets one point more, or loses its last one. At that pace too, or it would be a quarter as long.
TRAIL:
    ldr   r12, =D
    ldr   r12, [r12, #12]
    cmp   r12, #0
    ldrsheq r0, [r0, #0x40]        @ its points, what the function returns
    bxeq  lr
    push  {r4, r5, lr}
    ldr   pc, =0x0208C79C
UNTRAIL:
    ldr   r12, =D
    ldr   r12, [r12, #12]
    cmp   r12, #0
    ldrsheq r0, [r0, #0x40]
    bxeq  lr
    push  {r4, lr}
    ldr   pc, =0x0208C744

@ LETTERS: first word of 020790C0, was `push {r0, r1, r2, r3}`: a text appears (r1 = the time since the last step). A letter waits
@ 45 ms from the step in which the last one came: two steps of 1/30, but six of 1/120. So it gets its time at that pace.
LETTERS:
    ldr   r12, =D
    ldr   r12, [r12, #12]
    cmp   r12, #0
    moveq r1, #0
    beq   1f
    ldr   r12, =D
    ldr   r12, [r12]               @ D.hz
    cmp   r12, #2
    cmpeq r1, #0x88
    movlo r1, #0x88
1:  push  {r0, r1, r2, r3}
    ldr   pc, =0x020790C4

@ SUMS: site 020C4AE4, was `bx lr`, the end of the SDK's function that gives a thread its divider and square root back
@ (r1 = 040002B0). Writing them starts both again, 34 cycles of the bus for a division. A thread stopped between "it has ended"
@ and reading the result reads it as soon as it goes on: late enough on a DS, too early with the ARM9 at x4 (the result was -1,
@ and a picture showed the start of the path instead of the place where SpongeBob was). Here they end first.
SUMS:
    ldrh  r0, [r1, #-0x30]         @ 04000280
    tst   r0, #0x8000
    bne   SUMS
1:  ldrh  r0, [r1]
    tst   r0, #0x8000
    bne   1b
    bx    lr

@ Sleeps until D.tick is r0 or more.
halt_until_tick:
    ldr   r1, =D
    mrs   r12, cpsr
1:  orr   r2, r12, #0x80
    msr   cpsr_c, r2
    ldr   r3, [r1, #4]
    subs  r3, r3, r0
    msrpl cpsr_c, r12
    bxpl  lr
    mov   r3, #0
    mcr   p15, 0, r3, c7, c0, 4
    msr   cpsr_c, r12
    nop
    nop
    b     1b
    .ltorg
    .section .note.GNU-stack,"",%progbits
