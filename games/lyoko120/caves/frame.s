@ One step of the game is one 60th of a second. The whole game draws with one function (0x020564A0), which draws every
@ object of the scene again from its fields. At 120 Hz a step draws twice: first with every object half way between its
@ last place and this one (scene.s), then as it is. The logic runs once, as in the original.
@
@   VBlank                         VBlank                      VBlank
@   | logic, draw the half way     | draw the real one         | next step
@   |                              | shows: half way           | shows: the real one (when the original shows it)
@
@ Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had; writing 2 asks for it. Anywhere else HZ stays 0
@ and every hook only does what the game did.

@ VB: site 0x0204D94C (the game's VBlank handler), was `str r12, [r1]`. Counts every VBlank. Keeps r0-r3.
VB:
    str   r12, [r1]
    push  {r0, r1}
    ldr   r0, =DATA
    ldr   r1, [r0, #TICK]
    add   r1, r1, #1
    str   r1, [r0, #TICK]
    pop   {r0, r1}
    bx    lr

@ COUNT: site 0x020033B4 (main loop), was `ldr r10, [r0]`: how many 60ths of a second the logic has to advance.
@ Keeps r0, r1, r8. It is also just before the buttons are read: a step does not need all the time up to its first picture,
@ so it starts as late as the last ones allow (PEAK: the most lines they used; MARGIN lines are kept free).
COUNT:
    ldr   r10, [r0]
    ldr   r12, =DATA
    ldr   r2, [r12, #HZ]
    cmp   r2, #0
    bxeq  lr
1:  ldr   r2, [r12, #TICK]
    ldr   r3, [r12, #STEPT]
    subs  r2, r2, r3
    movs  r10, r2, asr #1
    beq   1b                       @ never two steps in one 60th
    add   r3, r3, r10, lsl #1
    str   r3, [r12, #STEPT]
    ldr   r2, [r12, #TICK]         @ this step is on time but the pictures are one VBlank ahead of it (left so by a slow
    cmp   r2, r3                   @ step): move them, or there would never again be time for the ones half way
    ldreq r3, [r12, #SHOWT]
    addeq r3, r3, #1
    cmpeq r2, r3
    streq r3, [r12, #SHOWT]
    ldr   r3, [r12, #STEPT]
    mov   r2, #0
    str   r2, [r12, #BEGIN]
    ldr   r2, [r12, #USEDOK]       @ only after a step with its two pictures, and if this one is on time
    cmp   r2, #0
    ldrne r2, [r12, #TICK]
    cmpne r2, #0
    bxeq  lr
    cmp   r2, r3
    ldreq r3, [r12, #SHOWT]
    cmpeq r2, r3
    bxne  lr
    push  {r0, r1, lr}
    mov   r0, #0
    str   r0, [r12, #USEDOK]
    ldr   r1, [r12, #PEAK]
    rsb   r1, r1, #263-MARGIN      @ line to start at, counted from the VBlank
2:  ldr   r0, [r12, #TICK]
    cmp   r0, r2
    bne   3f
    bl    LINE
    str   r0, [r12, #BEGIN]
    cmp   r0, r1
    blt   2b
3:  pop   {r0, r1, lr}
    bx    lr

@ r0 = lines since the last VBlank. Uses r3.
LINE:
    mov   r3, #0x04000000
    ldrh  r0, [r3, #6]
    subs  r0, r0, #192
    addmi r0, r0, #256
    addmi r0, r0, #7
    bx    lr

@ READY: site 0x020571C8, was `mov r0, #0`: the picture is ready, now it waits for the VBlank. After the one half way:
@ how many lines this step used.
READY:
    ldr   r12, =DATA
    ldr   r0, [r12, #HALF]
    cmp   r0, #0
    bxeq  lr
    push  {r4, lr}
    bl    LINE
    ldr   r1, [r12, #BEGIN]
    ldr   r2, [r12, #TICK]
    ldr   r3, [r12, #SHOWT]
    cmp   r2, r3
    movne r0, #0x108               @ late
    movne r1, #0
    sub   r0, r0, r1
    ldr   r1, [r12, #PEAK]
    tst   r2, #2                   @ it comes down one line every two steps
    subeq r1, r1, #1
    cmp   r1, r0
    movlt r1, r0
    str   r1, [r12, #PEAK]
    mov   r0, #1
    str   r0, [r12, #USEDOK]
    mov   r0, #0
    pop   {r4, lr}
    bx    lr

@ RENDER: site 0x020564A0 (first instruction of the function that draws), r0 = renderer.
RENDER:
    push  {r4-r11, lr}
    mov   r4, r0
    ldr   r5, =DATA
    ldr   r0, [r5, #MAGIC]
    ldr   r1, =0x30594C43
    cmp   r0, r1
    beq   1f
    mov   r0, #0                   @ the first time: whatever was in this memory goes away
    mov   r2, #0x100
2:  subs  r2, r2, #4
    str   r0, [r5, r2]
    bne   2b
    str   r1, [r5, #MAGIC]
1:  mov   r1, #0x05000000
    sub   r1, r1, #0x600
    ldr   r0, [r1, #0x80]
    cmp   r0, #2
    strne r2, [r5, #HZ]
    movne r0, #0
    bne   3f
    str   r0, [r1, #0x80]          @ in every step: a saved state does not keep it
    ldr   r1, [r5, #HZ]
    cmp   r1, #0
    bne   3f
    str   r0, [r5, #HZ]
    ldr   r1, [r5, #TICK]
    str   r1, [r5, #SHOWT]
    str   r1, [r5, #STEPT]
    mov   r1, #0
    str   r1, [r5, #PREVN]
    str   r1, [r5, #USEDOK]
    mov   r1, #208
    str   r1, [r5, #PEAK]
3:  cmp   r0, #0
    beq   7f
    ldr   r0, =0x021035C4          @ a film is playing: it has its own timing
    ldr   r0, [r0]
    cmp   r0, #0
    beq   4f
    ldr   r1, [r0]
    ldr   r1, [r1, #0x18]
    blx   r1
    cmp   r0, #0
    movne r1, #0
    strne r1, [r5, #PREVN]
    ldrne r1, [r5, #TICK]
    strne r1, [r5, #SHOWT]
    bne   7f
4:  ldr   r6, [r5, #TICK]
    ldr   r7, [r5, #SHOWT]
    subs  r6, r6, r7               @ VBlanks since the last real picture: 0 = there is time for the one half way
    movne r0, #0
    moveq r0, #1
    bl    SNAP                     @ keeps this step's places; r0 = 1: puts the ones half way in the objects
    mov   r8, r0
    bl    KEEP                     @ and what the logic drew by itself (text.s)
    mov   r0, r8
    cmp   r6, #0
    bne   6f
    cmp   r0, #0
    beq   5f
    mov   r0, #1
    str   r0, [r5, #HALF]
    bl    KHALF
    ldr   r7, =0x020EDCFC          @ over 20 sprites, the ones of the same depth change order with this counter: the two
    ldr   r8, [r7]                 @ pictures of a step get the same one, the original's
    ldr   r9, =0x02176B3C          @ and the same number for the next see-through model (polygon ID, 32 to 63 in turns)
    ldr   r10, [r9]
    mov   r0, r4
    bl    ORIG
    str   r8, [r7]
    str   r10, [r9]
    mov   r0, #0
    str   r0, [r5, #HALF]
    bl    KBACK
    mov   r0, #1
    str   r0, [r5, #HALFDONE]
    bl    RESTORE
    b     6f
5:  bl    RESTORE                  @ a cut: the last picture stays for this VBlank
    ldr   r7, [r5, #SHOWT]
8:  ldr   r0, [r5, #TICK]
    cmp   r0, r7
    beq   8b
6:  mov   r0, r4
    bl    ORIG
    mov   r0, #0
    str   r0, [r5, #HALFDONE]
    ldr   r0, [r5, #SHOWT]         @ the next step counts from when this one had to be seen, so a late one is made up for
    add   r0, r0, #2
    ldr   r1, [r5, #TICK]
    sub   r2, r1, r0
    cmp   r2, #2
    movcs r0, r1                   @ very late (loads), or early: from now
    str   r0, [r5, #SHOWT]
    pop   {r4-r11, pc}
7:  mov   r0, r4
    bl    ORIG
    pop   {r4-r11, pc}

ORIG:
    push  {r4-r11, lr}
    ldr   pc, =0x020564A4

@ CLEAR: site 0x02066890, was `push {lr}`: forgets the triangles drawn in this step. Not after the picture half way.
CLEAR:
    ldr   r12, =DATA
    ldr   r12, [r12, #HALF]
    cmp   r12, #0
    bxne  lr
    push  {lr}
    ldr   pc, =0x02066894

@ ANIM: site 0x02033A7C, was `push {r4, lr}`: next frame of a sprite's animation. Not after the picture half way.
ANIM:
    ldr   r12, =DATA
    ldr   r12, [r12, #HALF]
    cmp   r12, #0
    bxne  lr
    push  {r4, lr}
    ldr   pc, =0x02033A80

@ TEX: site 0x02089518 (`bleq`), was `addeq r0, r0, #0x1000`: a texture's animation goes on by one frame. With a picture
@ half way, half a frame in each. Keeps the flags (Z = 1). r10 = the model's view, [sp, #4] = number of this picture.
TEX:
    ldr   r1, =DATA
    ldr   r2, [r1, #HALF]
    ldr   r1, [r1, #HALFDONE]
    cmp   r2, #0
    bne   1f
    cmp   r1, #0
    beq   2f
    ldr   r1, [r10, #0x54]         @ was this one drawn half way?
    ldr   r2, [sp, #4]
    add   r1, r1, #1
    cmp   r1, r2
    bne   2f
1:  add   r0, r0, #0x800
    cmp   r0, r0
    bx    lr
2:  add   r0, r0, #0x1000
    cmp   r0, r0
    bx    lr
    .ltorg
