@ One step of the game is one 60th of a second and draws the whole picture once. At 120 Hz it lasts two VBlanks and draws
@ it twice: first with the camera and every object half way from the last step, then as it is.
@
@   VBlank S+0 (line 0)            VBlank S+1                       VBlank S+2
@   | input, logic, draw half way  | its 2D goes out, draw as it is | its 2D goes out (the game's own code)
@   | screen: last step            | screen: half way               | screen: this step
@
@ Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had; writing 2 asks for it. Anywhere else HZ stays 0
@ and every hook only does what the game did.
@ MODE: 0 = the game's own code, 1 = drawing half way, 2 = drawing the real state after a half-way one.

@ IN: the app's "start of the step" (vtable + 0xA8, was 0x0204027D).
IN:
    push  {r0, r4, r5, lr}
    ldr   r4, =DATA
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    movne r0, #0
    strne r0, [r4, #HZ]
    bne   9f
    str   r0, [r5]                 @ asked in every step: a saved state brings the fields back, but not the display's rate
    ldr   r0, [r4, #HZ]
    add   r0, r0, #1
    cmp   r0, #3
    movhi r0, #3
    str   r0, [r4, #HZ]            @ 1 = asked now, 3 = the display and the library's counts have settled
    cmp   r0, #3
    bne   9f
    bl    ITCM
    ldr   r1, =0x027FFC3C          @ VBlanks (counted by the ARM7): the game measures its steps with them
    ldr   r0, [r1]
    ldr   r2, =0x021D8660
    ldr   r3, [r2]
    sub   r3, r0, r3
    add   r3, r3, #1
    lsr   r3, r3, #1
    sub   r0, r0, r3
    str   r0, [r2]
    cmp   r3, #1                   @ after a long step (a load) at once; else at line 0, always the same one: the buttons
    bhi   9f                       @ are one refresh newer there
    mov   r1, #0x04000000
1:  ldrh  r0, [r1, #6]             @ VCOUNT
    cmp   r0, #192
    bcs   1b
9:  pop   {r0, r4, r5, lr}
    ldr   r12, =0x0204027D
    bx    r12

@ DRAW: the app's draw (vtable + 0x2C, was 0x02040CE5; r0 = app, r1-r3).
DRAW:
    push  {r0-r11, lr}
    ldr   r4, =DATA
    mov   r5, r0
    ldr   r0, [r4, #HZ]
    cmp   r0, #3
    bne   9f
    ldr   r0, [r4, #STEP]
    add   r0, r0, #1
    str   r0, [r4, #STEP]
    mov   r0, #0
    str   r0, [r4, #SCENECAM]
    str   r0, [r4, #MODELKEY]
    str   r0, [r4, #CAMCUT]
    str   r0, [r4, #CAMD]
    str   r0, [r4, #CAMD+4]
    str   r0, [r4, #CAMBACK]
    str   r0, [r4, #CAMBACK+4]
    str   r0, [r4, #DUAL]
    add   r1, r5, #0x100           @ menus with 3D on both screens: known by what the scene's second engine does at VBlank
    ldr   r1, [r1]
    cmp   r1, #0
    ldrne r1, [r1, #0x80]
    cmpne r1, #0
    ldrne r1, [r1]
    ldrne r1, [r1, #0xB0]
    ldr   r2, =0x0204220D
    ldr   r3, =0x02048681
    cmp   r1, r2
    cmpne r1, r3
    moveq r0, #1
    streq r0, [r4, #DUAL]
    mov   r0, #1
    str   r0, [r4, #MODE]
    bl    SIDE
    ldmia sp, {r0-r3}
    ldr   r12, =0x02040CE5
    bl    CALL
    bl    CAMREAL
    bl    HALFAC
    mov   r0, #1
    mov   r1, #1
    ldr   r12, =0x020E3758         @ OS_WaitIrq(1, VBlank)
    bl    CALL
    mov   r0, #1
    str   r0, [r4, #PHASE]         @ the next VBlank is one of the original's
    adr   lr, 1f                   @ the frame of 0x020235C8 (the app's work after the VBlank): from its second part on
    push  {r3, lr}
    ldr   r12, =0x020235F5
    bx    r12
1:                                 @ (its pop took both)
    ldr   r12, =0x020E23F5         @ what 0x02023210 does before a picture
    bl    CALL
    ldr   r12, =0x020E2441
    bl    CALL
    ldr   r0, =0x0217BAF8
    ldr   r1, =0x0217BA78
    ldr   r0, [r0, #8]
    str   r0, [r1, #0x20]
    ldr   r1, =0x021D85A4
    mov   r0, #0
    strb  r0, [r1, #2]
    mov   r0, #2
    str   r0, [r4, #MODE]
    bl    SIDE
    ldmia sp, {r0-r3}
    ldr   r12, =0x02040CE5
    bl    CALL
    mov   r0, #0
    str   r0, [r4, #MODE]
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    ldrne r0, [r4, #COUNT]
    ldrne r1, =0x021D85D4
    strne r0, [r1]
    pop   {r0-r11, pc}
9:  mov   r0, #0
    str   r0, [r4, #MODE]
    ldmia sp, {r0-r3}
    ldr   r12, =0x02040CE5
    bl    CALL
    pop   {r0-r11, pc}
CALL:
    bx    r12

@ SIDE: menus with 3D on both screens draw one screen per picture and copy it to show it again in the next one; the
@ lowest bit of the count of steps (0x021D85D4) says which, for the draw functions and at the VBlank (VBL). The two
@ pictures of a step go one to each: the half-way one with the bit set, the real one without. 60 a second for both, not 30.
SIDE:
    ldr   r0, [r4, #DUAL]
    cmp   r0, #0
    bxeq  lr
    ldr   r1, =0x021D85D4
    ldr   r0, [r1]
    ldr   r2, [r4, #MODE]
    cmp   r2, #1
    streq r0, [r4, #COUNT]
    orr   r0, r0, #1
    subne r0, r0, #1
    str   r0, [r1]
    bx    lr

@ HALFAC: the end of a picture (0x020408B8), without what counts time (sound, fades, sleep mode) and the
@ scene's part (vtable + 0xB0), which deletes the objects that are over. r5 = app.
HALFAC:
    push  {r6, r7, lr}
    ldr   r6, =0x021D1E88          @ the 2D layers
    ldrb  r0, [r6, #4]
    cmp   r0, #0
    blne  LAYERSHALF
    ldr   r6, =0x021D57D0          @ the two stores of textures: what was used in this picture
    ldrb  r0, [r6, #4]
    cmp   r0, #0
    movne r0, r6
    ldrne r12, =0x0201362D
    blne  CALL
    ldr   r6, =0x021D29FC
    ldrb  r0, [r6, #4]
    cmp   r0, #0
    movne r0, r6
    ldrne r12, =0x0201362D
    blne  CALL
    mrs   r7, cpsr
    orr   r0, r7, #0x80
    msr   cpsr_c, r0
    ldr   r1, =0x04000540
    mov   r0, #1
    str   r0, [r1]
    add   r1, r5, #0x100
    strb  r0, [r1, #0x33]
    msr   cpsr_c, r7
    pop   {r6, r7, pc}

@ VBL: the game's VBlank interrupt (0x01FFA34C): a list of 12 functions. At 120 Hz the ones that count time (fades) run
@ in every second VBlank; the app's (0x020409BD: it hands over the finished picture) in all of them.
VBL:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    mov   r7, #0
    ldr   r0, [r4, #HZ]
    cmp   r0, #3
    bne   1f
    ldr   r7, [r4, #PHASE]         @ 1 = this one is the original's
    eor   r0, r7, #1
    str   r0, [r4, #PHASE]
    eor   r7, r7, #1
1:  ldr   r5, =0x021D8A4C
    add   r6, r5, #0x60
2:  ldr   r1, [r5, #4]
    cmp   r1, #0
    beq   3f
    cmp   r7, #0
    beq   4f
    ldr   r0, =0x020409BD
    cmp   r0, r1
    bne   3f
4:  ldr   r0, [r4, #DUAL]
    ldr   r2, [r4, #HZ]
    cmp   r0, #1
    cmpeq r2, #3
    ldr   r8, =0x021D85D4
    ldr   r3, [r8]
    push  {r3, r8}
    bne   5f
    ldr   r2, [r4, #MODE]
    orr   r3, r3, #1
    cmp   r2, #1
    subne r3, r3, #1
    str   r3, [r8]
5:  ldr   r0, [r5]
    mov   r12, r1
    bl    CALL
    pop   {r3, r8}
    str   r3, [r8]
    cmp   r0, #0
    streq r0, [r5, #4]
3:  add   r5, r5, #8
    cmp   r5, r6
    bcc   2b
    ldr   r1, =0x027E3FF8
    ldr   r0, [r1]
    orr   r0, r0, #1
    str   r0, [r1]
    pop   {r4-r8, pc}

@ ITCM: codes cannot write there: its sites are patched from here (table PATCHES: address, original word, new word).
ITCM:
    ldr   r0, =PATCHES
1:  ldmia r0!, {r1-r3}
    cmp   r1, #0
    bxeq  lr
    ldr   r12, [r1]
    cmp   r12, r2
    streq r3, [r1]
    b     1b
    .ltorg
