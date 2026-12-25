@ The draw lists of the step, halfway from the step before.
@
@ Each model instance and the camera keep two buffers and flip them when they are drawn after a change, so the
@ other buffer still holds the last step: +0x8C picks the matrix (+0x28 + 0x30 * i), +0x88 the pose (+0x14 * i),
@ the one being sent is 1 - i. An instance whose index did not change since the last step has not moved.
@ Everything overwritten goes to the SAVE stack and comes back after sending, last first.
blend_all:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    @ swap the node and shadow tables: current -> last step's
    ldr   r0, [r4, #NODES_N - DATA]
    ldr   r1, [r4, #NODES_C - DATA]
    ldr   r2, [r4, #NODES_OC - DATA]
    str   r0, [r4, #NODES_ON - DATA]
    str   r1, [r4, #NODES_OC - DATA]
    str   r2, [r4, #NODES_C - DATA]
    ldr   r0, [r4, #SHAD_N - DATA]
    ldr   r1, [r4, #SHAD_C - DATA]
    ldr   r2, [r4, #SHAD_OC - DATA]
    str   r0, [r4, #SHAD_ON - DATA]
    str   r1, [r4, #SHAD_OC - DATA]
    str   r2, [r4, #SHAD_C - DATA]
    mov   r0, #0
    str   r0, [r4, #NODES_N - DATA]
    str   r0, [r4, #SHAD_N - DATA]
    str   r0, [r4, #CURSOR - DATA]
    ldr   r0, =SAVE
    str   r0, [r4, #SAVE_P - DATA]

    ldr   r0, =RENDER
    ldr   r0, [r0]
    ldr   r5, [r0]              @ the 7 lists
    mov   r6, #0
1:  ldr   r7, [r5, r6, lsl #2]
    ldr   r8, [r7, #0xC]
    ldr   r7, [r7, #4]
2:  subs  r8, r8, #1
    bmi   3f
    ldr   r9, [r7], #4
    ldr   r0, [r9]
    ldr   r0, [r0, #0x14]
    ldr   r1, =SEND_MODEL
    cmp   r0, r1
    ldreq r9, [r9, #4]
    beq   4f
    ldr   r1, =SEND_ACTOR
    cmp   r0, r1
    ldreq r9, [r9, #0xBC]
    beq   4f
    ldr   r1, =SEND_CAMERA
    cmp   r0, r1
    bleq  camera
    beq   2b
    ldr   r1, =SEND_SHADOW
    cmp   r0, r1
    bleq  shadow
    b     2b
4:  bl    instance
    b     2b
3:  add   r6, r6, #1
    cmp   r6, #7
    blt   1b
    pop   {r4-r11, lr}
    bx    lr

@ r9 = instance
instance:
    push  {r5-r8, lr}
    ldr   r6, [r9, #0x8C]
    ldr   r7, [r9, #0x88]
    orr   r0, r9, r6
    orr   r0, r0, r7, lsl #1
    bl    node_seen             @ r0 = the bits of the buffers that flipped, | 4
    movs  r8, r0
    beq   9f
    ldrb  r0, [r9, #0xDA]       @ 1: the bones are written straight into the model (pose.s)
    cmp   r0, #0
    bicne r8, r8, #2
    ldrne r0, [r9, #0xCC]
    cmpne r0, #0
    blne  pose_blend
    tst   r8, #1
    beq   1f
    mov   r2, #0x30
    add   r1, r9, #0x28
    mla   r1, r2, r6, r1        @ last step's
    rsb   r0, r6, #1
    add   r3, r9, #0x28
    mla   r0, r2, r0, r3        @ this one's
    bl    mix_matrix
1:  tst   r8, #2
    beq   9f
    mov   r2, #0x14
    mul   r1, r7, r2
    ldr   r6, [r9, r1]          @ pose of the last step: (count, array) of rotations, moves, scales
    rsb   r0, r7, #1
    mul   r1, r0, r2
    ldr   r5, [r9, r1]          @ and of this one
    cmp   r5, #0
    cmpne r6, #0
    beq   9f
    mov   r7, #9                @ words of an entry after its number
    bl    pose_array
    add   r5, r5, #8
    add   r6, r6, #8
    mov   r7, #3
    bl    pose_array
    add   r5, r5, #8
    add   r6, r6, #8
    bl    pose_array
9:  pop   {r5-r8, lr}
    bx    lr

@ r5, r6 = (count, array) now and before, r7 = words
pose_array:
    push  {r5, r6, r8, lr}
    ldr   r8, [r5]
    ldr   r0, [r6]
    cmp   r0, r8
    ldr   r5, [r5, #4]
    ldr   r6, [r6, #4]
    movne r8, #0
1:  subs  r8, r8, #1
    bmi   2f
    add   r0, r5, #4
    add   r1, r6, #4
    mov   r2, r7
    ldr   r3, =TURN_MAX
    bl    close
    addeq r0, r5, #4
    addeq r1, r6, #4
    moveq r2, r7
    bleq  mix
    add   r5, r5, r7, lsl #2
    add   r5, r5, #4
    add   r6, r6, r7, lsl #2
    add   r6, r6, #4
    b     1b
2:  pop   {r5, r6, r8, lr}
    bx    lr

@ r9 = camera: two blocks of 0xE0 at +4, index +0x1C4, +0x30 view (4x3), +0x60 and +0xA0 projections (4x4). It is in two
@ lists, the second time it is already halfway. Returns with Z set.
@ A turn is rounded down to 1/4096, and this times a place 100,000 units from the middle of the map is a pixel: the whole
@ picture shook where the camera hardly turned. What the rounding of each element takes at the camera's own place (+0x24)
@ is given back in the move.
camera:
    push  {r5-r11, lr}
    ldr   r6, [r9, #0x1C4]
    orr   r7, r9, r6
    ldr   r0, [r4, #NODES_N - DATA]
    ldr   r1, [r4, #NODES_C - DATA]
1:  subs  r0, r0, #1
    bmi   2f
    ldr   r2, [r1], #4
    cmp   r2, r7
    beq   9f
    b     1b
2:  mov   r0, r7
    bl    node_seen
    cmp   r0, #4
    bls   9f
    mov   r2, #0xE0
    add   r1, r9, #4
    mla   r5, r2, r6, r1        @ last step's
    rsb   r0, r6, #1
    mla   r8, r2, r0, r1        @ this one's
    add   r0, r8, #0x30
    add   r1, r5, #0x30
    add   r2, r8, #0x24
    mov   r9, #0
    mov   r10, #0
    mov   r11, #0
3:  ldr   r3, [r2], #4
    ldr   r6, [r0], #4
    ldr   r7, [r1], #4
    eor   r6, r6, r7
    tst   r6, #1
    addne r9, r9, r3
    ldr   r6, [r0], #4
    ldr   r7, [r1], #4
    eor   r6, r6, r7
    tst   r6, #1
    addne r10, r10, r3
    ldr   r6, [r0], #4
    ldr   r7, [r1], #4
    eor   r6, r6, r7
    tst   r6, #1
    addne r11, r11, r3
    add   r3, r8, #0x30
    cmp   r2, r3
    blo   3b
    ldr   r6, [r4, #SAVE_P - DATA]
    mov   r0, r3
    add   r1, r5, #0x30
    bl    mix_matrix
    cmp   r0, #0
    beq   9f                    @ a cut: keep the projection too
    ldr   r0, [r4, #SAVE_P - DATA]
    cmp   r0, r6
    beq   9f                    @ no room to save it: nothing was mixed
    add   r0, r8, #0x54
    ldmia r0, {r1-r3}
    add   r1, r1, r9, asr #13
    add   r2, r2, r10, asr #13
    add   r3, r3, r11, asr #13
    stmia r0, {r1-r3}
    add   r0, r8, #0x60
    add   r1, r5, #0x60
    mov   r2, #32
    bl    mix
9:  cmp   r0, r0
    pop   {r5-r11, lr}
    bx    lr

@ r9 = shadow: one 4x3 matrix at +8, so the last step's is kept here
shadow:
    push  {r5-r8, lr}
    ldr   r5, [r4, #SHAD_N - DATA]
    cmp   r5, #SHAD_MAX
    bge   9f
    add   r0, r5, #1
    str   r0, [r4, #SHAD_N - DATA]
    ldr   r0, [r4, #SHAD_C - DATA]
    mov   r1, #52
    mla   r0, r5, r1, r0
    str   r9, [r0], #4
    add   r1, r9, #8
    mov   r2, #12
1:  ldr   r3, [r1], #4
    str   r3, [r0], #4
    subs  r2, r2, #1
    bne   1b
    ldr   r5, [r4, #SHAD_ON - DATA]
    ldr   r1, [r4, #SHAD_OC - DATA]
2:  subs  r5, r5, #1
    bmi   9f
    ldr   r0, [r1], #52
    cmp   r0, r9
    bne   2b
    sub   r1, r1, #48
    add   r0, r9, #8
    bl    mix_matrix
9:  pop   {r5-r8, lr}
    bx    lr

@ r0 = pointer | buffer bits. Notes it for the next step and returns 4 | the bits that differ from the last one (0
@ when it was not there). The lists hardly change order: the search goes on from the last hit.
node_seen:
    push  {r5-r7, lr}
    ldr   r1, [r4, #NODES_N - DATA]
    cmp   r1, #NODES_MAX
    ldrlt r2, [r4, #NODES_C - DATA]
    strlt r0, [r2, r1, lsl #2]
    addlt r1, r1, #1
    strlt r1, [r4, #NODES_N - DATA]
    ldr   r1, [r4, #NODES_ON - DATA]
    ldr   r2, [r4, #NODES_OC - DATA]
    ldr   r3, [r4, #CURSOR - DATA]
    mov   r5, r1
1:  subs  r5, r5, #1
    movmi r0, #0
    bmi   2f
    cmp   r3, r1
    movge r3, #0
    ldr   r6, [r2, r3, lsl #2]
    add   r3, r3, #1
    eor   r7, r6, r0
    cmp   r7, #4
    bhs   1b
    orr   r0, r7, #4
    str   r3, [r4, #CURSOR - DATA]
2:  pop   {r5-r7, lr}
    bx    lr

@ r0 = 4x3 matrix now, r1 = before. Halfway if they are close, returns r0 = 1 if so, else 0
mix_matrix:
    push  {r5, r6, lr}
    mov   r5, r0
    mov   r6, r1
    mov   r2, #9
    ldr   r3, =TURN_MAX
    bl    close
    bne   1f
    add   r0, r5, #36
    add   r1, r6, #36
    mov   r2, #3
    ldr   r3, =MOVE_MAX
    bl    close
    bne   1f
    mov   r0, r5
    mov   r1, r6
    mov   r2, #12
    bl    mix
    mov   r0, #1
    pop   {r5, r6, lr}
    bx    lr
1:  mov   r0, #0
    pop   {r5, r6, lr}
    bx    lr

@ Z set if no word of r0 is further than r3 from r1's (r2 words)
close:
    push  {r4, r5, lr}
1:  ldr   r4, [r0], #4
    ldr   r5, [r1], #4
    subs  r4, r4, r5
    rsbmi r4, r4, #0
    cmp   r4, r3
    bhi   2f
    subs  r2, r2, #1
    bne   1b
2:  pop   {r4, r5, lr}
    bx    lr

@ r2 words at r0 become the middle of r0's and r1's, the originals go to SAVE. Full: left as they are.
mix:
    push  {r4-r7, lr}
    ldr   r7, =SAVE_P
    ldr   r3, [r7]
    add   r4, r3, r2, lsl #2
    ldr   r5, =SAVE_END - 8
    cmp   r4, r5
    bhi   2f
    add   r6, r0, r2, lsl #2
    str   r0, [r4], #4          @ the entry's end: address, count
    str   r2, [r4], #4
    str   r4, [r7]
1:  ldr   r4, [r0]
    ldr   r5, [r1], #4
    str   r4, [r3], #4
    sub   r4, r4, r5
    add   r4, r5, r4, asr #1
    str   r4, [r0], #4
    cmp   r0, r6
    blo   1b
2:  pop   {r4-r7, lr}
    bx    lr

restore_all:
    push  {r4-r6, lr}
    ldr   r4, =SAVE_P
    ldr   r5, =SAVE
    ldr   r3, [r4]
1:  cmp   r3, r5
    bls   3f
    ldr   r2, [r3, #-4]
    ldr   r0, [r3, #-8]
    sub   r3, r3, #8
    sub   r3, r3, r2, lsl #2
    mov   r1, r3
2:  ldr   r6, [r1], #4
    str   r6, [r0], #4
    subs  r2, r2, #1
    bne   2b
    b     1b
3:  str   r5, [r4]
    bl    poses_restore
    pop   {r4-r6, lr}
    bx    lr
    .ltorg
