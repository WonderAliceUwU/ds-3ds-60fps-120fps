@ Ways in and out of frame.c (SITES in notes/build_codes.py says where each one is put).
    .syntax unified
    .arm
    .text
    .global SCROLL, BLEND, OAMH, OAMR, ADD, ADDR, ADDQ, ADDS, WINH, WINV

@ Register writers (was str r1, [r0]; bx lr follows)
SCROLL:
    ldr   pc, =scroll
BLEND:
    ldr   pc, =blend

@ 0x0202A2A4 (was strh r0, [r2, #64]) and 0x0205E22C (was strh r0, [r1, #4])
WINH:
    push  {r2, lr}
    mov   r1, r0
    mov   r0, #0
    blx   window
    pop   {r2, lr}
    mov   r0, #192
    bx    lr
WINV:
    mov   r1, r0
    mov   r0, #1
    ldr   pc, =window

@ Sprites: 0x02020368 and 0x020205E4 (r0 list, r1 its pieces; x and y in [sp, #8]; who: r4 when an animation asks, or the drawing)
OAMH:
    push  {r0-r3, ip, lr}
    ldr   r2, =0x0201C9D8
    bl    OAMLOG
    pop   {r0-r3, ip, lr}
    push  {r4-r9, sl, fp, lr}
    ldr   pc, =0x0202036C
OAMR:
    push  {r0-r3, ip, lr}
    ldr   r2, =0x0201CA84
    bl    OAMLOG
    pop   {r0-r3, ip, lr}
    push  {r3-r9, sl, fp, lr}
    ldr   pc, =0x020205E8
OAMLOG:
    ldr   r3, [sp, #20]
    cmp   r3, r2
    ldr   r2, [sp, #24]
    eorne r1, r1, r2, ror #12
    eorne r1, r1, r3, ror #20
    moveq r1, r4
    ldr   r3, [r0, #1032]
    ldr   r2, =0x02122800
    cmp   r0, r2
    moveq r0, #1
    movne r0, #2
    add   r2, sp, #32
    ldr   pc, =ask

@ 3D pieces: the calls to 0x01FF8128 (ADD), 0x01FF8828 (ADDR, and ADDS from 0x020224C0) and 0x01FF85DC (ADDQ). Who: r4, the drawing's file. Not r5,
@ the place in the list of animations: it is another one in every step.
ADD:
    push  {r0-r3, ip, lr}
    mov   r1, r4
    bl    LOG3
    pop   {r0-r3, ip, lr}
    ldr   pc, =0x01FF8128
ADDS:
    push  {r0-r3, ip, lr}
    mov   r1, r0
    b     1f
ADDR:
    push  {r0-r3, ip, lr}
    mov   r1, r4
1:  bl    LOG3
    pop   {r0-r3, ip, lr}
    ldr   pc, =0x01FF8828
LOG3:
    add   r2, sp, #24
2:  ldr   r3, =0x0211F550
    ldr   r3, [r3]
    mov   r0, #0
    ldr   pc, =ask
ADDQ:
    push  {r0-r3, ip, lr}
    eor   r1, r0, r1, lsl #8
    eor   r1, r1, r2, lsl #16
    ldr   r0, [sp, #32]
    eor   r1, r1, r0, lsl #26
    add   r2, sp, #44
    bl    2b
    pop   {r0-r3, ip, lr}
    ldr   pc, =0x01FF85DC
    .ltorg
