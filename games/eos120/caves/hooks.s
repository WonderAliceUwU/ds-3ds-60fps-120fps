@ Ways in and out of frame.c. Each one replaces one instruction of the game (see SITES in notes/build_codes.py).
    .syntax unified
    .arm
    .text
    .global VBL, LINE0, FRAME

@ 0x02003704, the game's VBlank interrupt (was push {r3, lr}). At 120 Hz it hears every second one.
VBL:
    push  {r3, lr}
    bl    vblank
    cmp   r0, #0
    popeq {r3, pc}
    ldr   pc, =0x02003708

@ 0x02003754, line 0 (was ldr r1, [pc, #24]): it wakes the thread that reads the buttons and starts a step.
LINE0:
    ldr   r0, =D
    ldr   r1, [r0, #4]              @ D.odd: the refresh in the middle of a step
    cmp   r1, #0
    bxne  lr
    ldr   r1, =0x020AEF7C
    ldr   pc, =0x02003758

@ 0x0200350C, the step of whatever mode is on (was blx r10).
FRAME:
    push  {r4, lr}
    blx   r10
    mov   r4, r0
    bl    after
    mov   r0, r4
    pop   {r4, pc}
    .ltorg
