@ Where the game's code is left and joined again. C code in frame.c, stream.c and sprites.c; addresses in notes/build_codes.py.
    .syntax unified
    .arm
    .text
    .global VB, STEP, LATE, PRESENT, RECORD, NODE, DARK, halt_until_tick

@ VB: the game's VBlank handler in the SDK's table (027E16A8). At 120 Hz (T = 2) the game only gets to know of every second one.
VB:
    ldr   r1, =D
    ldr   r0, [r1]                 @ D.hz
    cmp   r0, #2
    bne   1f
    ldr   r0, [r1, #4]             @ D.tick
    add   r0, r0, #1
    str   r0, [r1, #4]
    .if T == 2
    tst   r0, #1
    bxne  lr
    .endif
1:  ldr   pc, =0x01FFF158

@ STEP: site 0200083C, was `bl 01FFE900` (r0 = 0x13: the logic of a step).
STEP:
    push  {r0, r1, r2, lr}
    bl    step
    pop   {r0, r1, r2, lr}
    ldr   pc, =0x01FFE900

@ LATE: site 02000854, was `bl 01FFE900` (r0 = 0x10: clock, buttons, stylus). Waits for newer buttons first.
LATE:
    push  {r0, r1, r2, lr}
    bl    late
    pop   {r0, r1, r2, lr}
    ldr   pc, =0x01FFE900

@ PRESENT: first word of 020B57B8 (shows a step and waits), was `push {r4, r5, r6, lr}`.
PRESENT:
    push  {r4, r5, r6, lr}
    bl    present
    cmp   r0, #0
    popne {r4, r5, r6, pc}
    ldr   pc, =0x020B57BC

@ RECORD: first word of 01FFF1DC (sends a list to the 3D engine: r1 = where, r2 = bytes), was `push {r4, r5, r6, lr}`.
@ Lists of a model come through 01FFF184 (lr = 01FFF1D4): then the one who draws it has the renderable in r10 or r6.
RECORD:
    push  {r4, r5, r6, lr}
    ldr   r3, =D
    ldr   r3, [r3, #8]             @ D.rec
    cmp   r3, #0
    beq   3f
    mov   r0, #0
    ldr   r3, =0x01FFF1D4
    cmp   lr, r3
    bne   1f
    ldr   r3, [sp, #28]            @ lr of the caller of 01FFF184
    ldr   r0, =0x01FFF830
    cmp   r3, r0
    moveq r0, r10
    ldrne r0, [sp, #24]            @ its r6
    ldrh  r0, [r0, #0x7A]
    orr   r0, r0, #0x10000
1:  bl    record
    cmp   r0, #0
    popne {r4, r5, r6, pc}
    mov   r1, r4                   @ (never here: record() always takes it)
3:  ldr   pc, =0x01FFF1E0

@ NODE: site 020B862C, was `strh r0, [r8, #0x78]` (a renderable is made: r8; r6 = the node of the scene, r4 = the view).
NODE:
    strh  r0, [r8, #0x78]
    push  {r1, r2, r3, r12, lr}
    mov   r0, r6
    mov   r1, r4
    bl    node
    strh  r0, [r8, #0x7A]
    pop   {r1, r2, r3, r12, pc}

@ DARK: site 020B7DE4, was `bl 020C8F48`, in the function that darkens or fades the screen with a square (r8, r7: its left and
@ right ends). One as wide as the screen goes on 64 pixels at each side, for a wider view; at 4:3 that is outside.
DARK:
    cmp   r8, #0
    cmpeq r7, #256
    mvneq r8, #63
    addeq r7, r7, #64
    ldr   pc, =0x020C8F48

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
