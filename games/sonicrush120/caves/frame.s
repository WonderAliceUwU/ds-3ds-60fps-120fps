@ One step of the game is one 60th of a second. At 120 Hz a step lasts two VBlanks:
@
@   VBlank S                      S+1                  S+2
@   | logic (nothing sent to 3D)  | send the real 3D   |
@   | send the half-way 3D        |                    |
@   |                             | shows: 1/2 way     | shows: the real state (when the original shows it)
@
@ Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had; writing 2 asks for it, writing 1 goes
@ back to 60. Anywhere else REC stays 0 and every hook only does what the game did.
@
@ STEP: site 0x02000BA4, was `bl 0x02037C60` (every task: logic and drawing).
STEP:
    push  {r4-r6, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #MAGIC]
    ldr   r1, =0x53523132
    cmp   r0, r1
    beq   1f
    mov   r0, #0                   @ first time since power-on
    mov   r2, #0x100
2:  subs  r2, r2, #4
    str   r0, [r4, r2]
    bne   2b
    str   r1, [r4, #MAGIC]
1:  mov   r0, #0
    str   r0, [r4, #REC]
    str   r0, [r4, #SWAPREQ]
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    bne   to60
    ldr   r0, =0x022C5C80          @ first word of the stages' overlay (the menus' one starts with another)
    ldr   r0, [r0]
    ldr   r1, =0xE92D4010
    cmp   r0, r1
    bne   to60
    ldr   r0, =0x02087CB8          @ wireless: one exchange per VBlank
    ldr   r0, [r0]
    tst   r0, #0x100
    bne   to60
    ldr   r6, =0x027FFC3C          @ VBlanks since power-on
    ldr   r6, [r6]
    ldr   r0, [r4, #HZ]
    cmp   r0, #2
    beq   on
    mov   r0, #2                   @ the display changes at the next VBlank: this step is a normal one
    str   r0, [r5]
    str   r0, [r4, #HZ]
    str   r0, [r4, #FIRST]
    mov   r0, #0
    str   r0, [r4, #VALID]
    b     run
to60:
    ldr   r0, [r4, #HZ]
    cmp   r0, #2
    bne   run
    mov   r0, #1
    str   r0, [r5]
    str   r0, [r4, #HZ]
    str   r0, [r4, #DOWN]          @ the current VBlank is still a short one: wait for two
    mov   r0, #0
    str   r0, [r4, #VALID]
    b     run
on:
    ldr   r0, [r4, #SV]            @ VBlank this step should have started at
    ldr   r1, [r4, #FIRST]
    cmp   r1, #0
    movne r0, r6
    sub   r1, r6, r0
    cmp   r1, #2                   @ (unsigned) early or more than a step late: start counting again
    movhi r0, r6
    str   r0, [r4, #SV]
    mov   r0, #0
    str   r0, [r4, #FIRST]
    mov   r0, #1
    str   r0, [r4, #REC]
    bl    STREAM_NEW
    bl    SPR_NEW
run:
    ldr   r12, =0x02037C60
    blx   r12
    pop   {r4-r6, pc}

@ SWAP: site 0x02000C30, was `str r1, [r0]` (SWAP_BUFFERS). While recording, the 3D is sent later.
SWAP:
    push  {r4, lr}
    ldr   r4, =DATA
    ldr   r12, [r4, #REC]
    cmp   r12, #0
    streq r1, [r0]
    strne r1, [r4, #SWAPV]
    movne r12, #1
    strne r12, [r4, #SWAPREQ]
    pop   {r4, pc}

@ RESET: site 0x02000BD0, was `bl 0x02030538` (L+R+START+SELECT, does not return): back to 60 Hz.
RESET:
    ldr   r1, =DATA
    ldr   r2, [r1, #HZ]
    cmp   r2, #2
    moveq r2, #1
    streq r2, [r1, #HZ]
    ldreq r1, =0x04FFFA80
    streq r2, [r1]
    ldr   r12, =0x02030538
    bx    r12

@ SOUND: site 0x0203024C, was `bl 0x0201B3A0` (the sound driver's work of each step) in the game's VBlank work,
@ which also runs for the picture in between: not twice.
SOUND:
    ldr   r0, =DATA
    ldr   r0, [r0, #INHALF]
    cmp   r0, #0
    bxne  lr
    ldr   r12, =0x0201B3A0
    bx    r12

@ LATER: site 0x0203022C, was `bl 0x02036F94` (in the same VBlank work: the tasks that ask for the line where the
@ palettes change in zone 2, and for line 200 to change them back). The DS gets here at line 207. With a faster
@ ARM9 it can be exactly at line 200, and then the part above the water has the wrong palettes for one picture.
LATER:
    ldr   r0, =DATA
    ldr   r0, [r0, #REC]
    cmp   r0, #0
    beq   2f
    ldr   r0, =0x0236AC18          @ zone 2's water
    ldr   r0, [r0]
    cmp   r0, #0
    beq   2f
    mov   r1, #0x04000000
1:  ldrh  r0, [r1, #6]             @ VCOUNT
    sub   r0, r0, #192
    cmp   r0, #14
    bcc   1b
2:  ldr   r12, =0x02036F94
    bx    r12

@ Wait for the next VBlank, as the game does (the bit is set by its VBlank handler).
WAITVB:
    ldr   r1, =0x027E3FF8
    ldr   r0, [r1]
    bic   r0, r0, #1
    str   r0, [r1]
    ldr   r12, =0x02000079
    bx    r12

@ PRESENT: site 0x02000C48, was `blx 0x02000078` (wait for the VBlank). After it the game shows the real state.
PRESENT:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #REC]
    cmp   r0, #0
    bne   1f
    ldr   r0, [r4, #DOWN]
    cmp   r0, #0
    movne r0, #0
    strne r0, [r4, #DOWN]
    blne  WAITVB
    bl    WAITVB
    pop   {r4-r11, pc}
1:  bl    STREAM_END
    ldr   r5, =0x027FFC3C
    ldr   r0, [r5]
    ldr   r1, [r4, #SV]
    add   r2, r1, #2
    str   r2, [r4, #SV]            @ when the next step should start
    cmp   r0, r1
    bne   late
    bl    PLACES                   @ backgrounds, sprites, water line: half way
    bl    STREAM_HALF
    bl    DOSWAP
    bl    WAITVB
    ldr   r1, =0x02087CC4
    ldr   r0, [r1]
    ldr   r1, =0x02087CB8
    str   r0, [r1]
    mov   r0, #1
    str   r0, [r4, #INHALF]
    ldr   r12, =0x0203005C         @ the game's own VBlank work: registers, sprites, tiles and palettes
    blx   r12
    mov   r0, #0
    str   r0, [r4, #INHALF]
    ldr   r1, =0x02087CB8          @ flags changed by that work: the game copies them the other way after the wait
    ldr   r0, [r1]
    ldr   r1, =0x02087CC4
    str   r0, [r1]
    bl    PLACES_BACK
    ldr   r0, [r4, #SENT]
    cmp   r0, #0
    bne   2f                       @ the real 3D is already on screen
    ldr   r12, =0x02004310         @ start of a 3D picture, as the game does before each step
    blx   r12
    ldr   r12, =0x02004180
    blx   r12
    bl    STREAM_REAL
    bl    DOSWAP
2:  mov   r0, #1
    str   r0, [r4, #VALID]
    bl    WAITVB
    pop   {r4-r11, pc}
late:                              @ the step used up the time of the picture in between: only the real one
    bl    PLACES_KEEP
    ldr   r0, [r4, #SENT]
    cmp   r0, #0
    bleq  STREAM_REAL
    bl    DOSWAP
    b     2b
DOSWAP:
    ldr   r0, [r4, #SWAPREQ]
    cmp   r0, #0
    ldrne r0, [r4, #SWAPV]
    ldrne r1, =0x04000540
    strne r0, [r1]
    bx    lr
    .ltorg
