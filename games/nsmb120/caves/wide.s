@ Levels in widescreen: more level at both sides of the upper screen, not a stretched picture. An extra apart from the 120
@ codes, which works with them or without them. See games/nsmb120wide/GAME.md.
@
@ WideMelon draws the sides if the game asks for it (0x04FFFA84: reads how many pixels more there are at each side | the
@ screens with room for them << 8 (1 top, 2 bottom) | 0x400, or 0 if it can't draw them; what is written: the pixels | the
@ screens << 24).
@
@ WDATA: +0 how many pixels more are being drawn at each side, or 0.

@ W_STEP: site 0x02004F1C, was `bl 0x02014A30`: once a step, after reading the buttons. The code is in memory that the
@ game keeps closed (GATE opens it), so it is entered through GATE.
W_STEP:
    push  {r4, lr}
    ldr   r12, =0x02014A30
    blx   r12
    ldr   r4, =WDATA
    ldr   r3, =0x04FFFA84
    ldr   r2, [r3]
    ldr   r0, =0x0203BD34         @ scene
    ldrh  r0, [r0]
    cmp   r0, #3                  @ a level
    movne r2, #0
    ldr   r0, =0x0208547C         @ the screen of the level: 0 the upper one
    tst   r2, #0x100
    moveq r2, #0
    and   r2, r2, #0xFF
    str   r2, [r4]
    cmp   r2, #0
    orrne r2, r2, #0x01000000
    str   r2, [r3]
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
    ldr   pc, =0x0200AE9C
