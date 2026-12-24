@ Pokemon SoulSilver (US), 120 pictures a second outside the free overworld: ways into the C caves (menu.c, layers.c).
    .syntax unified
    .arm
    .global VBL, SUMMARY, TASK, BRIGHTNESS, FADE, SOUND, BEGIN, SETOFFSET, RUNSCROLL, SWAPREQ, sprites_body, MODEL3D, model_body
@ The game's VBlank interrupt 0x0201A08C, site 0x0201A094 (was ldr r2,[r3,r1] + orrs r0,r2), after its push {r3,lr}: all of
@ it is done in menu.c. One word and not at the entry: codes are written during the VBlank, when it may be running.
VBL:
    bl    vblank
    pop   {r3, lr}
    bx    lr
@ Bg_SetOffset, site 0x0201BCA6 (Thumb, was adds r0,r4,r6 + ldr r1,[r0,#0x14]): r4 BgConfig, r5 layer, r6 = layer * 0x2C.
@ It writes the register at once, in the middle of the step. Now it waits for the end, together with the sprites.
SETOFFSET:
    ldr   r3, =D
    ldr   r0, [r3]              @ mode
    ldr   r1, [r3, #20]         @ logic
    ands  r0, r0, r1
    mrsne r1, cpsr              @ interrupts (VBlank tasks, lines) write at once, as always
    andne r1, r1, #0x1F
    cmpne r1, #0x12
    beq   1f
    cmp   r5, #7
    bhi   1f
    str   r4, [r3, #32]         @ bg
    ldr   r0, [r3, #36]
    mov   r1, #1
    orr   r0, r0, r1, lsl r5
    str   r0, [r3, #36]         @ mine
    ldr   lr, =0x0201BCF9       @ pop {r4-r6,pc}
    bx    lr
1:  add   r0, r4, r6
    ldr   r1, [r0, #0x14]
    bx    lr
@ Bg_RunScheduledUpdates, entry 0x0201EEB4: notes which layers are in use. Was push {r4,lr}, movs r4,r0, bl (scrolls).
RUNSCROLL:
    ldr   r3, =D
    str   r0, [r3, #32]
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =0x0201EFCD
    blx   r12
    mov   r0, r4
    ldr   r12, =0x0201EECD
    blx   r12
    mov   r0, #0
    strh  r0, [r4, #4]
    strh  r0, [r4, #6]
    pop   {r4, pc}
@ The game asks for the swap of the 3D side, entry 0x02026E50: with who asks.
SWAPREQ:
    mov   r2, lr
    ldr   r3, =scene_swap
    bx    r3
@ A Pokemon's summary writes the swap register by itself: site 0x0208DEF0 (was movs r1,#1 + str r1,[r0]; r0 = register).
SUMMARY:
    ldr   r3, =D
    ldr   r3, [r3]              @ mode
    cmp   r3, #0
    moveq r1, #1
    streq r1, [r0]
    bxeq  lr
    mov   r0, #1
    mov   r1, #0
    b     SWAPREQ
@ PokemonSpriteManager_DrawSprites 0x02008120 after its first call: push {r3-r7,lr}, sub sp,#0x20, adds r5,r0,#0.
sprites_body:
    push  {r3-r7, lr}
    sub   sp, sp, #0x20
    mov   r5, r0
    ldr   r3, =0x0200812B
    bx    r3
@ Easy3D: draw a model, entry 0x0201F554 (r0 object, r1 position, r2 turn, r3 size): with who asks.
MODEL3D:
    push  {r12, lr}
    str   lr, [sp]
    bl    scene_model
    pop   {r12, lr}
    bx    lr
@ The game's own after push {r4-r6,lr}, adds r5,r0,#0, adds r0,r1,#0, adds r4,r2,#0, adds r6,r3,#0, blx (position).
model_body:
    push  {r4-r6, lr}
    mov   r5, r0
    mov   r0, r1
    mov   r4, r2
    mov   r6, r3
    ldr   r12, =0x020BEFD4
    blx   r12
    ldr   r12, =0x0201F563
    bx    r12
@ Main loop, site 0x02000DB4 (was bl 0x0201A4DC, which reads the keys): the step begins.
BEGIN:
    push  {r3, lr}
    bl    begin
    ldr   r12, =0x0201A4DD
    blx   r12
    pop   {r3, lr}
    bx    lr
@ In the free overworld at 120 these ran 4 times too fast: the banner with the name of the place, fades that go on after
@ a door, sound fades. There they run in one step of 4. T.step is counted by scene_begin, FLAG by the gate.
@ SysTaskManager_ExecuteTasks, site 0x0201F8A8 (was ldr r1,[r0,#0x10] + blx r2, back at 0x0201F8AC): r2 = the task.
TASK:
    ldr   r1, [r0, #0x10]
    ldr   r3, =0x021EF8F9       @ overlay 1: banner
    cmp   r2, r3
    bxne  r2
    ldr   r3, =0x023DF0F0
    ldrb  r3, [r3]
    cmp   r3, #0
    bxeq  r2
    ldr   r3, =T
    ldr   r3, [r3]
    tst   r3, #3
    bxeq  r2
    bx    lr
BRIGHTNESS:                     @ main loop 0x02000E2A, was bl 0x0200B594
    ldr   r12, =0x0200B595
    b     1f
FADE:                           @ 0x02000E2E, was bl 0x0200FB2C
    ldr   r12, =0x0200FB2D
    b     1f
SOUND:                          @ 0x02000E3C, was bl 0x02004208
    ldr   r12, =0x02004209
1:  ldr   r3, =0x023DF0F0
    ldrb  r3, [r3]
    cmp   r3, #0
    ldrne r3, =T
    ldrne r3, [r3]
    tstne r3, #3
    bxeq  r12
    bx    lr
    .ltorg
