@ One pass of the main loop, and the extra picture after it.
@
@ The game runs 60 fixed steps a second, 1 VBlank each. It keeps them. While the display refreshes at 120 Hz a step
@ has two VBlanks:
@   first:  STEP itself: sends the 3D of step k-1, runs the logic of step k and fills the draw lists
@   second: sends the lists of step k with everything halfway between k-1 and k (blend.s), then puts it all back
@ so the screen shows k-1, k-1/2, k, k+1/2... Nothing the logic reads changes: it is the original game's, step by step.
@
@ Site 0x02000D24 (main loop): `bl STEP`. r0 is its argument.
frame:
    push  {r4-r8, lr}
    mov   r8, r0
    ldr   r4, =DATA
    ldr   r0, [r4]
    ldr   r1, =MAGIC
    cmp   r0, r1
    blne  init
    mov   r0, #0                @ no models posed yet in this step
    str   r0, [r4, #POSE_N - DATA]
    ldr   r0, =POOL
    str   r0, [r4, #POSE_P - DATA]
    ldr   r5, =VCOUNTER
    ldr   r6, =SYNC_FLAGS
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #2
    bne   1f
    @ At 120 Hz the game's own catch-up (a second, undrawn step after two late syncs) would count a VBlank as a
    @ step. Here a step is due every 2: ask for the catch-up only when a whole step is missing.
    ldr   r1, [r5]
    ldr   r2, [r4, #DUE - DATA]
    subs  r3, r1, r2
    movmi r3, #0
    cmp   r3, #16               @ after a long load: start counting again
    movgt r2, r1
    movgt r3, #0
    cmp   r3, #2
    movlt r0, #0
    movge r0, #1
    addge r2, r2, #2
    add   r2, r2, #2
    str   r2, [r4, #DUE - DATA]
    strb  r0, [r6, #4]
    strb  r0, [r6, #8]
1:  mov   r0, r8
    ldr   r12, =STEP
    blx   r12

    ldr   r7, =SPEED_REG
    ldr   r0, [r7]
    cmp   r0, #2
    bne   back_to_60            @ no 120 Hz here: the original game
    ldr   r12, =WIRELESS_ON     @ at 120 Hz two consoles would lose the step between them
    blx   r12
    cmp   r0, #0
    bne   back_to_60
    ldr   r0, =RENDER
    ldr   r8, [r0]
    ldr   r0, [r8]
    ldr   r0, [r0, #4]          @ list 1: the camera. Empty: menus, comics, loading
    ldr   r0, [r0, #0xC]
    cmp   r0, #0
    beq   back_to_60
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #2
    beq   1f
    mov   r0, #2                @ 60 -> 120 Hz from the next refresh
    str   r0, [r7]
    str   r0, [r4, #MODE - DATA]
    ldr   r0, [r5]
    str   r0, [r4, #DUE - DATA]
    b     forget
1:  str   r0, [r7]
    ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
    subs  r0, r0, r1
    bpl   forget                @ the step took its two VBlanks: no time for the extra picture

    mov   r0, #1
    bl    sprites               @ halfway sprites, the picture on screen now is k-1
    ldr   r12, =RESET_3D
    blx   r12
    bl    blend_all
    @ A cartridge read and the 3D sending cannot overlap (the SDK stops the machine): the game holds its reads while
    @ it sends, and so does this. The reads left for the step stay the same.
    ldr   r6, =STREAM
    ldr   r6, [r6]
    mov   r0, r6
    ldr   r12, =STREAM_STOP
    blx   r12
    mov   r0, r8
    ldr   r12, =START_SEND      @ waits (send_wait)
    blx   r12
    bl    restore_all
    mov   r0, r6
    ldrb  r1, [r6, #0x53]
    mov   r2, #1
    strb  r2, [r6, #0x53]
    ldr   r12, =STREAM_GO
    blx   r12
    ldr   r12, =SWAP_3D
    blx   r12
    ldr   r12, =VBLANK_SYNC
    blx   r12
    mov   r0, #0
    bl    sprites
    pop   {r4-r8, lr}
    bx    lr

back_to_60:
    ldr   r0, [r4, #MODE - DATA]
    mov   r1, #1
    cmp   r0, #2
    str   r1, [r4, #MODE - DATA]
    streq r1, [r7]
@ Nothing to blend from in the next step.
forget:
    mov   r0, #0
    str   r0, [r4, #NODES_N - DATA]
    str   r0, [r4, #SHAD_N - DATA]
    bl    sprites_keep
    pop   {r4-r8, lr}
    bx    lr

@ First call: the area still holds start-up code.
init:
    mov   r0, #0
    ldr   r2, =POOL_END
    mov   r3, r4
1:  str   r0, [r3], #4
    cmp   r3, r2
    blo   1b
    str   r1, [r4]
    mov   r0, #1
    str   r0, [r4, #MODE - DATA]
    ldr   r0, =NODES_A
    str   r0, [r4, #NODES_C - DATA]
    ldr   r0, =NODES_B
    str   r0, [r4, #NODES_OC - DATA]
    ldr   r0, =SHAD_A
    str   r0, [r4, #SHAD_C - DATA]
    ldr   r0, =SHAD_B
    str   r0, [r4, #SHAD_OC - DATA]
    bx    lr

@ Site 0x02083414 (START_SEND): `bl SEND_LISTS`. The game sends the 3D from an interrupt while the logic of the next
@ step already writes the bones and the shadows it is sending. At 120 Hz each picture has to be of one moment: wait.
send_wait:
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =SEND_LISTS
    blx   r12
    ldr   r1, =DATA
    ldr   r1, [r1, #MODE - DATA]
    cmp   r1, #2
    moveq r0, r4
    ldreq r12, =WAIT_SEND
    blxeq r12
    pop   {r4, lr}
    bx    lr

@ Site 0x0208DE30: `b` instead of `bx lr`, the end of the SDK's restore of the divider when a thread comes back.
@ The music thread may cut the main one between "the division is done" and reading it. The restore starts the division
@ again and does not wait: on a DS the way back takes longer, with the ARM9 at x3 or x4 it does not, and the game reads
@ half a result (seen without codes too: wrong loading areas, it can also crash). Wait here.
div_ready:                      @ r1 = square root control, 0x040002B0
    ldrh  r0, [r1, #-0x30]      @ divider control
    tst   r0, #0x8000
    ldrheq r0, [r1]
    tsteq r0, #0x8000
    bne   div_ready
    bx    lr
    .ltorg
