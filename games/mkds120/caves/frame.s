@ The picture in between. The game's logic keeps its 60 steps a second; at 120 Hz a step lasts two VBlanks:
@
@   VBlank S                 S+1                      S+2
@   | logic, draw 1/2 way    | draw the real state    |
@   |                        | shows: 1/2 way         | shows: the real state (when the original shows it)
@
@ RENDER: site 0x0203A378 (ARM bl), was `bl 0x02062284` (race_render), which it calls once or twice.
@ - Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had. Anywhere else this only jumps to
@   race_render, so the game is the original.
@ - Stays at 60 Hz: wireless and Wi-Fi races (one exchange per VBlank), and cameras that draw 3D on both
@   screens (the game changes screen every step).
@ - SV is the VBlank a step starts at. If the logic alone ended after S+1, there is no time for the picture in
@   between: it is skipped and the real one is shown on time.
@ - The loop's own wait (0x02037658) shows no picture and does not wait when a VBlank passed since the last
@   one: bit 0 of its flags is set again after the VBlank in the middle.
RENDER:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    mov   r0, #1
    str   r0, [r4, #RACING]
    ldr   r0, [r4, #STEP]
    add   r10, r0, #1
    str   r10, [r4, #STEP]
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    bne   plain
    ldr   r0, =0x0217A9E0         @ wireless
    ldr   r0, [r0]
    cmp   r0, #0
    ldrne r0, [r0]
    cmpne r0, #0
    bne   plain
    ldr   r0, =0x021759A0         @ race configuration
    ldr   r0, [r0]
    ldr   r1, [r0, #8]            @ mode: 5 = Wi-Fi
    cmp   r1, #5
    ldrne r1, [r0, #0xC]          @ display: 0 race, 1 title, 2 replay, others: intros, award, credits
    cmpne r1, #3
    bhs   plain
    ldr   r0, =0x0217AA4C         @ current camera
    ldr   r0, [r0]
    ldr   r1, [r0, #CAMMODE]
    cmp   r1, #0
    bne   plain
    ldr   r7, =0x027FFC3C         @ VBlanks since power-on
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    bne   1f
    mov   r0, #1                  @ first step: the display changes at the next VBlank
    str   r0, [r4, #HZ]
    mov   r0, #2
    str   r0, [r5]
    ldr   r0, [r7]
    add   r0, r0, #1
    str   r0, [r4, #SV]
    b     full
1:  ldr   r6, [r4, #SV]
    ldr   r0, [r7]
    subs  r1, r0, r6              @ VBlanks since the step started
    movmi r6, r0
    cmp   r1, #6
    movhs r6, r0
    add   r2, r6, #2
    str   r2, [r4, #SV]
    sub   r1, r0, r6
    cmp   r1, #1
    bhi   full                    @ more than a step late: the loop skips a picture by itself
    beq   late
    mov   r9, #1
    bl    WALK
    bl    SAVE
    ldr   r12, =0x02062284
    blx   r12
    bl    UNDO
    mov   r9, #2
    bl    WALK
    ldr   r0, [r7]
    sub   r0, r0, r6
    cmp   r0, #1
    bhs   setbit                  @ too long: this picture takes the place of the real one
    ldr   r0, =0x02175580         @ swap, as in 0x02037658
    ldr   r1, [r0]
    ldrh  r0, [r1, #0xA]
    cmp   r0, #1
    bne   setbit
    ldr   r1, [r1, #0x6C]
    ldrb  r2, [r1, #3]
    ldrb  r1, [r1, #2]
    orr   r1, r1, r2, lsl #1
    ldr   r0, =0x04000540
    str   r1, [r0]
    mov   r0, #1
    mov   r1, #1
    ldr   r12, =0x0200C894        @ wait for the VBlank
    blx   r12
    ldr   r12, =0x0214A9D0        @ G3X_Reset, as at the start of a step
    blx   r12
    bl    SETBIT
    pop   {r4-r11, lr}
    ldr   pc, =0x02062284
late:
    bl    SETBIT
full:
    mov   r9, #0
    bl    WALK
    pop   {r4-r11, lr}
    ldr   pc, =0x02062284
setbit:
    bl    SETBIT
    pop   {r4-r11, pc}
plain:
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    movne r0, #0
    strne r0, [r4, #HZ]
    movne r0, #1
    strne r0, [r5]
    pop   {r4-r11, lr}
    ldr   pc, =0x02062284

SETBIT:
    ldr   r0, =0x02175580
    ldr   r0, [r0]
    ldrb  r1, [r0, #0xD8]
    orr   r1, r1, #1
    strb  r1, [r0, #0xD8]
    bx    lr

@ START: site 0x02037A40 (ARM b), was `push {r4, lr}`: the start of every turn of every scene's loop. A turn
@ without RENDER is not a race: back to 60 Hz, and nothing kept from before is used (STEP jumps).
START:
    ldr   r0, =DATA
    ldr   r1, [r0, #RACING]
    cmp   r1, #0
    mov   r1, #0
    str   r1, [r0, #RACING]
    bne   1f
    ldr   r2, [r0, #STEP]
    add   r2, r2, #2
    str   r2, [r0, #STEP]
    ldr   r2, [r0, #HZ]
    cmp   r2, #0
    beq   1f
    str   r1, [r0, #HZ]
    ldr   r2, =0x04FFFA80
    mov   r1, #1
    str   r1, [r2]
1:  push  {r4, lr}
    ldr   pc, =0x02037A44
    .ltorg
