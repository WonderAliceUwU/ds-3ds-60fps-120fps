@ Levels in widescreen: more level at both sides of the upper screen, not a stretched picture. An extra apart from the 120
@ codes, which works with them or without them. See games/nsmb120wide/GAME.md.
@
@ WideMelon draws the sides if the game asks for it (0x04FFFA84: reads how many pixels more there are at each side | the
@ screens with room for them << 8 (1 top, 2 bottom) | 0x400, or 0 if it can't draw them; what is written: the pixels | the
@ screens << 24).
@
@ WDATA: +0 how many pixels more are being drawn at each side, or 0. +4 how far the drawn camera is from the game's (20.12),
@ +8 the same in whole pixels, for sprites and figures. +12 the game's camera a step before, +16 1 if +4 and +12 are good, +20 which table of lines was new,
@ +24 1 in a place that stays in 4:3, +28 how many pixels there is room for, or 0 if this is not a level on the upper screen.

@ W_STEP: in place of 0x02015474 in the literal 0x02014A3C of 0x02014A30, which the main loop calls once a step after reading
@ the buttons, and LATER of the 120 codes too. The code is in memory that the game keeps closed (GATE opens it), so it is
@ entered through GATE.
W_STEP:
    push  {r4, lr}
    ldr   r12, =0x02015474
    blx   r12
    ldr   r4, =WDATA
    ldr   r3, =0x04FFFA84
    ldr   r2, [r3]
    ldr   r0, =0x0203BD34         @ scene
    ldrh  r0, [r0]
    cmp   r0, #3                  @ a level
    movne r2, #0
    ldr   r0, =0x04000304         @ the level is on the upper screen
    ldrh  r0, [r0]
    tst   r0, #0x8000
    moveq r2, #0
    tst   r2, #0x100
    moveq r2, #0
    and   r2, r2, #0xFF
    str   r2, [r4, #28]
    cmp   r2, #0                  @ if there is, W_LAYERS decides and asks: there may be a picture between the two
    streq r2, [r4]
    streq r2, [r4, #24]
    streq r2, [r3]
    pop   {r4, pc}

@ W_OUT: site 0x0209AD94, was `bl 0x0200AE9C` (r0 a point, r1 its box: x, y, half its width and height, r2 player -> r0 1 if
@ it is off the screen). It is what an object of a level asks before drawing itself: here the screen is wider. What puts
@ objects to sleep and takes them away (0x0200AED8, 80 pixels further) and what wakes them up stay as they were.
W_OUT:
    ldr   r12, =WDATA
    ldr   r12, [r12]
    ldr   r3, [r1, #8]
    add   r3, r3, r12, lsl #12
    str   r3, [r1, #8]
    ldr   r12, =WDATA
    ldr   r12, [r12, #8]
    ldr   r3, [r1]
    sub   r3, r3, r12
    str   r3, [r1]
    ldr   pc, =0x0200AE9C

@ W_LAYERS: site 0x020BAC98, was `bl 0x020AD270` (r0 the map object, r1 player): it notes where the layers go, once a step,
@ and the sprites' and the 3D camera take theirs later in the same step.
@ The game's camera stops with the end of the level at the edge of a screen of 256: the sides would show what there is
@ beyond, which is nothing or another place. So what is drawn has a camera of its own, that of the game held so that the
@ sides stop there too: up to 43 pixels away from it at the ends, the same one anywhere else. The game never sees it.
@ In a place narrower than the wide screen the picture is 4:3. If the ends change, the drawn camera goes there little by
@ little: 2 pixels a step more than the game's.
W_LAYERS:
    push  {r4-r11, lr}
    mov   r4, r0
    mov   r5, r1
    ldr   r12, =0x020AD270
    blx   r12
    ldr   r6, =WDATA
    ldr   r7, =0x020CAF20
    ldr   r7, [r7, r5, lsl #4]    @ r7 the camera of the level
    ldr   r8, [r6, #28]
    movs  r8, r8, lsl #12
    beq   5f
    mov   r9, #0                  @ r9 where the drawn one should be, from it
    ldr   r0, =0x0208B168
    ldr   r0, [r0]
    ldrh  r0, [r0, #2]
    tst   r0, #0x20               @ the places that go round do it every 256 pixels: the sides would show the middle again
    bne   4f
    ldr   r0, =0x020CAE60
    add   r0, r0, r5, lsl #3
    ldmia r0, {r1, r2}            @ the ends
    add   r1, r1, r8
    sub   r2, r2, r8
    sub   r2, r2, #0x100000
    cmp   r1, r2
    bgt   4f
    cmp   r7, r1
    sublt r9, r1, r7
    cmp   r7, r2
    subgt r9, r2, r7
    ldr   r0, [r6, #16]
    cmp   r0, #0
    beq   2f
    ldr   r0, [r6, #12]
    subs  r0, r7, r0
    rsblt r0, r0, #0
    cmp   r0, #0x40000            @ it did not walk there
    bgt   2f
    add   r0, r0, #0x2000
    ldr   r1, [r6, #4]
    sub   r2, r9, r1
    cmp   r2, r0
    addgt r9, r1, r0
    rsb   r3, r0, #0
    cmp   r2, r3
    sublt r9, r1, r0
2:  mov   r0, r8, lsr #12
    str   r0, [r6]
    orr   r0, r0, #0x01000000
    ldr   r1, =0x04FFFA84
    str   r0, [r1]
    mov   r0, #0
    str   r0, [r6, #24]
    mov   r0, r7, asr #12
    add   r1, r7, r9
    mov   r1, r1, asr #12
    sub   r1, r1, r0
    mov   r1, r1, lsl #12
    mov   r0, #1
    str   r9, [r6, #4]
    str   r1, [r6, #8]
    str   r7, [r6, #12]
    str   r0, [r6, #16]
    ldr   r10, =0x02085BF4
    ldr   r0, [r10, #8]           @ the level
    add   r0, r0, r9
    str   r0, [r10, #8]
    add   r4, r4, #0x400          @ the two behind, each at its own pace
    add   r0, r5, r5, lsl #1
    add   r4, r4, r0, lsl #2
    ldr   r11, =0x020CAC94        @ r11 which table of lines is new, 0 if none
    ldrb  r11, [r11]
    ldr   r0, [r6, #20]
    str   r11, [r6, #20]
    cmp   r0, r11
    moveq r11, #0
    ldrh  r0, [r4, #0x7E]
    bl    3f
    ldr   r1, =0x020CAD00         @ does it have a table?
    add   r1, r1, r5, lsl #1
    ldrh  r1, [r1]
    cmp   r1, #0
    bne   6f
    ldr   r1, [r10, #4]
    add   r1, r1, r0
    str   r1, [r10, #4]
    b     7f
6:  cmp   r11, #0                 @ 192 halves, in pixels
    beq   7f
    cmp   r11, #1
    ldreq r1, =0x020CAD18
    ldrne r1, =0x020CAD34
    ldr   r1, [r1]
    ldr   r2, =0x020CAF1C         @ the sum up to the pixel, not each part
    ldr   r2, [r2, r5, lsl #4]
    add   r0, r0, r2
    mov   r0, r0, asr #12
    sub   r0, r0, r2, asr #12
    cmp   r1, #0
    beq   7f
    mov   r2, #192
8:  ldrh  r3, [r1]
    add   r3, r3, r0
    strh  r3, [r1], #2
    subs  r2, r2, #1
    bne   8b
    sub   r0, r1, #0x180
    bl    W_CLEAN
7:  ldrh  r0, [r4, #0xAE]
    bl    3f
    ldr   r1, =0x020CAD50
    add   r1, r1, r5, lsl #1
    ldrh  r1, [r1]
    cmp   r1, #0
    bne   6f
    ldr   r1, [r10, #12]
    add   r1, r1, r0
    str   r1, [r10, #12]
    pop   {r4-r11, pc}
6:  cmp   r11, #0                 @ 192 words, 256 a pixel
    popeq {r4-r11, pc}
    cmp   r11, #1
    ldreq r1, =0x020CAD20
    ldrne r1, =0x020CAD1C
    ldr   r1, [r1]
    cmp   r1, #0
    popeq {r4-r11, pc}
    mov   r0, r0, asr #4
    mov   r2, #192
8:  ldr   r3, [r1]
    add   r3, r3, r0
    str   r3, [r1], #4
    subs  r2, r2, #1
    bne   8b
    sub   r0, r1, #0x300
    bl    W_CLEAN
    pop   {r4-r11, pc}
@ How far a layer goes with the drawn camera, and besides, all of it so far to the right that the picture starts, at the
@ left end, at column 0 as in the original: some pictures of 512 pixels do not join with themselves.
3:  ldr   r1, =0x020C7B48         @ how much of the camera's way a layer goes
    and   r0, r0, #15
    ldr   r1, [r1, r0, lsl #2]
    sub   r2, r9, r8
    smull r2, r3, r1, r2
    mov   r0, r2, lsr #12
    orr   r0, r0, r3, lsl #20
    add   r0, r0, r8
    bx    lr
4:  ldr   r1, =0x04FFFA84         @ too narrow
    mov   r0, #0
    str   r0, [r6]
    str   r0, [r1]
    mov   r0, #1
    str   r0, [r6, #24]
5:  mov   r0, #0
    str   r0, [r6, #4]
    str   r0, [r6, #8]
    str   r0, [r6, #16]
    str   r0, [r6, #20]
    pop   {r4-r11, pc}

@ W_CLEAN: r0 a table of lines: it is sent from memory, not from the cache.
W_CLEAN:
    mov   r1, #0x300
1:  mcr   p15, 0, r0, c7, c10, 1
    add   r0, r0, #32
    subs  r1, r1, #32
    bne   1b
    mcr   p15, 0, r1, c7, c10, 4
    bx    lr

@ W_SPRX: site 0x020CE448, was `ldr r2, [r2, r0, lsl #2]`: the camera of the sprites.
W_SPRX:
    ldr   r2, [r2, r0, lsl #2]
    ldr   r12, =WDATA
    ldr   r12, [r12, #8]
    add   r2, r2, r12
    bx    lr

@ W_3DX: site 0x020CE344, was `ldr r3, [r2, r4, lsl #2]`: the one of the 3D figures.
W_3DX:
    ldr   r3, [r2, r4, lsl #2]
    ldr   lr, =WDATA
    ldr   lr, [lr, #8]
    add   r3, r3, lr
    ldr   pc, =0x020CE348

@ W_COINS, W_TIME: sites 0x020A37EC (was `str r0, [sp, #20]`) and 0x020A3824 (was `str r2, [sp, #20]`): how far to the
@ right each counter of the upper screen is drawn, 0 in the original. At the ends of the wide picture.
W_COINS:
    ldr   r12, =WDATA
    ldr   r12, [r12]
    rsb   r12, r12, #0
    str   r12, [sp, #20]
    bx    lr
W_TIME:
    ldr   r12, =WDATA
    ldr   r12, [r12]
    str   r12, [sp, #20]
    bx    lr

@ W_SIGN: site 0x020FC1FC (was `asr r1, r1, #12`): x of the words that slide in and out at the end of a level. The original
@ leaves them 136 px left of the screen, where the wide picture still shows their last letter. Farther from the centre in
@ proportion to the wider picture; the centre stays. r3 is an argument of the call that follows.
W_SIGN:
    ldr   r12, =WDATA
    ldr   r12, [r12]
    asr   r1, r1, #12
    sub   r1, r1, #128
    mul   r12, r1, r12
    add   r1, r1, r12, asr #8
    add   r1, r1, #128
    bx    lr

@ W_CURTAIN: site 0x02013BC0 (was `bl 0x02013C00`: draws the shape r1 of a wipe, of size r2 (3 words, 20.12), which both the
@ game and SHAPED of the 120 codes write anew each time). From 8 on they are the curtains that go down and up when the level
@ changes screens in a pipe: 288 px wide in the original; 360 cover the wide picture.
W_CURTAIN:
    ldr   r12, =WDATA
    ldr   r12, [r12]
    cmp   r12, #1                 @ (0: not wide)
    cmphs r1, #8
    ldrhs r12, [r2]
    addhs r12, r12, r12, lsr #2
    strhs r12, [r2]
    ldr   pc, =0x02013C00

@ W_BARS: site 0x020A3714 (was `sub sp, sp, #28`), in the function that draws the counters: every level has it, and it runs
@ once for each picture, with the 120 codes too. Only in a place that stays in 4:3. WideMelon draws the 3D wider than the screen even so, and pieces of
@ water, clouds and figures would show at both sides. Two black rectangles there, in front of everything.
W_BARS:
    sub   sp, sp, #28
    ldr   r12, =WDATA
    ldr   r12, [r12, #24]
    cmp   r12, #0
    bxeq  lr
    push  {r0, lr}
    ldr   r12, =0x01FF9010        @ the geometry commands on their way go first
    blx   r12
    ldr   r0, =0x04000400
    mov   r1, #0
    str   r1, [r0, #0x40]         @ projection: keep it, and none
    str   r1, [r0, #0x44]
    str   r1, [r0, #0x54]
    mov   r2, #2
    str   r2, [r0, #0x40]         @ position: the same
    str   r1, [r0, #0x44]
    str   r1, [r0, #0x54]
    ldr   r2, =0x001F00C0         @ both faces, opaque
    str   r2, [r0, #0xA4]
    str   r1, [r0, #0xA8]         @ no texture
    str   r1, [r0, #0x80]         @ black
    mov   r2, #1
    str   r2, [r0, #0x100]        @ rectangles
    adr   r2, 2f
    ldr   r12, =0xF001            @ the nearest
    mov   r3, #8
1:  ldr   r1, [r2], #4
    str   r1, [r0, #0x8C]
    str   r12, [r0, #0x8C]
    subs  r3, r3, #1
    bne   1b
    str   r3, [r0, #0x104]
    str   r3, [r0, #0x40]         @ both back, position last
    mov   r2, #1
    str   r2, [r0, #0x48]
    mov   r1, #2
    str   r1, [r0, #0x40]
    str   r2, [r0, #0x48]
    pop   {r0, pc}
2:  .word 0x10001000, 0x10001700, 0xF0001700, 0xF0001000    @ y, x (4.12) from the edge of the screen (1) outwards
    .word 0x1000F000, 0x1000E900, 0xF000E900, 0xF000F000

@ W_FLUID: site 0x02165C30 (was `sub r5, r2, #0x1000`): x where the surface of water, lava or poison begins (what follows
@ rounds it down to 16 px). It is 446 px long and began at the left edge of the original screen. r6 and lr are loaded later.
W_FLUID:
    sub   r5, r2, #0x1000
    ldr   r6, =WDATA
    ldr   r2, [r6]
    sub   r5, r5, r2, lsl #12
    ldr   r2, [r6, #8]
    add   r5, r5, r2
    bx    lr
