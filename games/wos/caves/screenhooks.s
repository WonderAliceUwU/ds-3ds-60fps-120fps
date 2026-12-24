@ Spider-Man: Web of Shadows (USA) at 120: entry stubs of screen.c. F = 4 only.
    .syntax unified
    .arm
    .text
    .global first_look, next_look, plane_view, tile_upload_site, HOOKSEND

@ Sites 0x020067BC and 0x020067CC (were cmp r0, #2, followed by bge and blt): the flags say whether the loop may go on.
first_look:
    mov   r0, #1
    b     1f
next_look:
    mov   r0, #0
1:  push  {r3, lr}
    bl    frame
    cmp   r0, #2
    pop   {r3, pc}

@ Site 0x0201C1D4 (bl 0x020FA638, flat projection of a plane): r0 top, r1 bottom, r2 left, r3 right.
@ Moves the view by the part of a pixel that whole positions cannot say. r12 is free.
plane_view:
    push  {r4, r5}
    ldr   r12, =D
    ldr   r4, [r12, #32]        @ fx, fy
    ldr   r5, [r12, #36]
    add   r2, r2, r4
    add   r3, r3, r4
    add   r0, r0, r5
    add   r1, r1, r5
    pop   {r4, r5}
    ldr   r12, =0x020FA638
    bx    r12

@ Site 0x0201AD94 (bl 0x020147F4, queues a tile): r5 = the plane's tile store, r1 = where, r2 = data, r3 = size.
tile_upload_site:
    ldr   r12, [sp]             @ the callback the game gives (none)
    push  {r3, lr}
    str   r12, [sp, #-8]!
    mov   r0, r5
    bl    tile_upload
    add   sp, sp, #8
    pop   {r3, pc}
    .ltorg
HOOKSEND:
