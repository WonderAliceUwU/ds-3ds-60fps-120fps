@ Spider-Man 3 at 120: whose sprite is each one of the lists (for half.c). A key per sprite, stored by list position.
    .syntax unified
    .arm
    .text
    .global key_part11, key_part7, key_part8, key_letter, key_store, pen_sample, pen_x, pen_y, HOOKSEND

@ Site 0x020144BC (bl 0x02014320, adds one part of a drawing): r0 = object, r11 = part, r9 = place of the object.
key_part11:
    lsl   r12, r11, #24
    mov   r3, r9
    b     1f
@ Site 0x020147DC, the same with r7 = 6 * part. Turned or enlarged drawings.
key_part7:
    lsl   r12, r7, #23
    mov   r3, r9
    b     1f
@ Site 0x02014A48, the same with r8 = place. Reduced drawings.
key_part8:
    lsl   r12, r7, #23
    mov   r3, r8
1:  push  {r0, r1, r2, lr}
    bic   lr, r0, #0xff000000
    orr   r12, r12, lr
    ldm   r3, {r0, r1}
    lsl   r1, r1, #16
    lsl   r0, r0, #16
    orr   r1, r1, r0, lsr #16
    ldr   r3, =KEY
    stm   r3, {r1, r12}
    pop   {r0, r1, r2, lr}
    ldr   r12, =0x02014320
    bx    r12

@ Sites 0x02013FB8, 0x02014014 (bl 0x02015FB0, adds a letter): r6 = its place in the text, r4 = the letter.
key_letter:
    lsl   r12, r4, #24
    bic   r3, r6, #0xff000000
    orr   r3, r3, #0x00800000
    orr   r12, r12, r3
    ldr   r3, =KEY
    str   r12, [r3, #4]
    ldr   r12, =0x02015FB0
    bx    r12

@ Site 0x02015FD4 (was `strh r2, [r0, #4]`): r0 = the new sprite, in one of the two lists.
key_store:
    strh  r2, [r0, #4]
    ldr   r12, =0x0212D910
    sub   r12, r0, r12
    lsr   r12, r12, #1
    bic   r12, r12, #3          @ the second list starts at 0x40C: place 129
    ldr   r3, =KEYS
    add   r12, r12, r3
    ldr   r3, =KEY
    ldm   r3, {r2, r3}
    str   r3, [r12]
    str   r2, [r12, #0x440]     @ PLACES
    bx    lr
    .ltorg
@ The web sight goes where the stylus is. The gestures read the stylus 30 times a second (gate30.s), the sight reads it
@ here in every step. PEN = the last place (x, y << 16), PEN + 4 = the touch state it belongs to.
@ Site 0x02048870 (bl 0x02048694): r0 = where the sample goes (x, y, touching, wrong as halfwords), r1 = input manager.
pen_sample:
    push  {r0, r1, r2, lr}
    ldr   r12, =0x02048694
    blx   r12
    pop   {r0, r1, r2, lr}
    ldr   r12, [r0, #4]
    cmp   r12, #0
    bxeq  lr
    lsrs  r12, r12, #16
    ldreq r12, [r0]
    addeq r3, r1, #0x18
    ldreq r2, =PEN
    stmeq r2, {r12}
    streq r3, [r2, #4]
    bx    lr

@ Sites 0x0207C254 (ldr r0, [r4]) and 0x0207C264 (ldr r0, [r4, #4]): r4 = touch state. r1 and r2 are in use.
pen_x:
    ldr   r12, =PEN
    ldr   r0, [r12, #4]
    cmp   r0, r4
    ldrne r0, [r4]
    ldrheq r0, [r12]
    bx    lr
pen_y:
    ldr   r12, =PEN
    ldr   r0, [r12, #4]
    cmp   r0, r4
    ldrne r0, [r4, #4]
    ldrheq r0, [r12, #2]
    bx    lr
    .ltorg

HOOKSEND:
