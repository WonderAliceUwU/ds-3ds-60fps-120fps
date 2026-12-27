@ Dungeons: the map is drawn 33 tiles wide from the camera's; for the wide picture, 45 from 6 tiles before.
    .syntax unified
    .arm
    .text
    .global DCOL, DCOL2, FILL, FILLL, SKY, FADE, HAZE
DCOL:                                @ 0x02336F80 (was asr r9, r3, #3)
    push  {r0, r1}
    ldr   r0, =drawn
    mov   r1, #1
    str   r1, [r0]
    pop   {r0, r1}
    sub   r9, r3, #48
    asr   r9, r9, #3
    bx    lr
    .ltorg
DCOL2:                               @ 0x02337484 (was asr r9, r8, #3)
    sub   r9, r8, #48
    asr   r9, r9, #3
    bx    lr

@ The dark outside the light of a dungeon: 3D rectangles from 0 to 256 round the lit room, 48 more at each side.
@ r0 = the piece, with x of its 4 corners at +0 (left), +4 (right), +8 (left), +12 (right).
FILL:                                @ from side to side (was bl 0x0201F2A0)
    mov   r1, #304
    strh  r1, [r0, #4]
    strh  r1, [r0, #12]
FILLL:                               @ from the left side to the room
    mvn   r1, #47
    strh  r1, [r0]
    strh  r1, [r0, #8]
    ldr   pc, =0x0201F2A0

@ A sky or haze of 5 x 5 pictures of 256: the column that left by the left side comes back by the right one.
SKY:                                 @ 0x022F2CA8 (was sub r1, r3, r1)
    sub   r1, r3, r1
    cmn   r1, #300
    addlt r1, r1, #1280
    bx    lr

@ A plain rectangle as wide as the screen (scenes that go dark or light): 48 more at each side.
FADE:                                @ 0x0201F07C (was ldrh r1, [r4, #4]: its width). r0 = piece of the list, r4 = what is asked
    ldrh  r1, [r4]
    cmp   r1, #0
    ldrh  r1, [r4, #4]
    bxne  lr
    cmp   r1, #256
    bxne  lr
    mvn   r1, #47
    strh  r1, [r0, #4]
    mov   r1, #352
    bx    lr

@ Weather of a dungeon: 3 x 3 pictures of 128 that go round. One more column at each side.
HAZE:                                @ 0x02338B70 (was bl 0x0201F2A0). r0 = the piece, x at +0; r8 = its column
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =0x0201F2A0
    blx   r12
    cmp   r8, #1
    popeq {r4, pc}
    ldrh  r0, [r4]
    subcc r0, r0, #128
    addcs r0, r0, #128
    strh  r0, [r4]
    mov   r0, r4
    ldr   r12, =0x0201F2A0
    blx   r12
    pop   {r4, pc}
    .ltorg
