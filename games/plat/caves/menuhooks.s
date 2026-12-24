@ Pokemon Platinum (US), 120 pictures a second outside the free overworld: ways into the C caves (menu.c, layers.c).
    .syntax unified
    .arm
    .global SETOFFSET, RUNSCROLL
@ Bg_SetOffset, site 0x0201919E (Thumb, was adds r0,r4,r6 + ldr r1,[r0,#0x14]): r4 BgConfig, r5 layer, r6 = layer * 0x2C.
@ It writes the register at once, in the middle of the step. Now it waits for the end, together with the sprites.
SETOFFSET:
    ldr   r3, =D
    ldr   r0, [r3]              @ mode
    ldr   r1, [r3, #20]         @ logic
    ands  r0, r0, r1
    beq   1f
    cmp   r5, #7
    bhi   1f
    str   r4, [r3, #32]         @ bg
    ldr   r0, [r3, #36]
    mov   r1, #1
    orr   r0, r0, r1, lsl r5
    str   r0, [r3, #36]         @ mine
    ldr   lr, =0x020191DB       @ pop {r4-r6,pc}
    bx    lr
1:  add   r0, r4, r6
    ldr   r1, [r0, #0x14]
    bx    lr
@ Bg_RunScheduledUpdates, entry 0x0201C2B8: notes which layers are in use. Was push {r4,lr}, movs r4,r0, bl (scrolls).
RUNSCROLL:
    ldr   r3, =D
    str   r0, [r3, #32]
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =0x0201C3D1
    blx   r12
    mov   r0, r4
    ldr   r12, =0x0201C2D1
    blx   r12
    mov   r0, #0
    strh  r0, [r4, #4]
    strh  r0, [r4, #6]
    pop   {r4, pc}
    .ltorg
