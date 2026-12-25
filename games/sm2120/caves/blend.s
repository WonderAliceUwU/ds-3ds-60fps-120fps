@ The draw lists of the step, halfway from the step before.
@
@ Each model instance and the camera keep two buffers and flip them when they are drawn after a change, so the
@ other buffer still holds the last step. An instance whose index did not change since the last step has not moved.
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

    mov   r0, #0
    str   r0, [r4, #POSE_N - DATA]
    str   r0, [r4, #SCENE - DATA]
    str   r0, [r4, #CUT - DATA]

    ldr   r0, =RENDER
    ldr   r0, [r0]
    ldr   r5, [r0]              @ the 4 lists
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
    ldrne r1, =SEND_ACTOR2
    cmpne r0, r1
    ldrne r1, =SEND_ACTOR3
    cmpne r0, r1
    addeq r9, r9, #0x200
    ldreq r9, [r9, #0xF4]
    beq   4f
    ldr   r1, =SEND_SCENE
    cmp   r0, r1
    ldreq r9, [r9, #0x2F4 - 0x5A8]
    streq r0, [r4, #SCENE - DATA]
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
    mov   r0, #0
    str   r0, [r4, #SCENE - DATA]
    b     2b
3:  add   r6, r6, #1
    cmp   r6, #4
    blt   1b
    ldr   r0, [r4, #CUT - DATA]
    cmp   r0, #0
    blne  restore_all           @ another shot of a scene: the new one, whole, twice
    pop   {r4-r11, lr}
    bx    lr

@ r9 = instance: two blocks of 0x40 bytes, the one being sent is 1 - [+0x80]. In a block +0 pose, +4 matrix (4x3)
instance:
    push  {r5-r8, lr}
    ldr   r6, [r9, #0x80]
    orr   r0, r9, r6
    bl    node_seen             @ r0 = 1 if the buffers flipped, | 4
    tst   r0, #1
    beq   9f
    add   r5, r9, r6, lsl #6    @ last step's
    rsb   r0, r6, #1
    add   r6, r9, r0, lsl #6    @ this one's
    add   r0, r6, #4
    add   r1, r5, #4
    bl    mix_matrix
    ldr   r8, [r6]              @ poses: (count, array of 4x3 matrices)
    ldr   r5, [r5]
    cmp   r8, #0
    cmpne r5, #0
    beq   9f
    ldr   r7, [r8]
    ldr   r0, [r5]
    cmp   r0, r7
    bne   9f
    ldr   r6, [r8, #4]
    ldr   r5, [r5, #4]
    ldr   r0, [r4, #SCENE - DATA]
    cmp   r0, #0
    blne  scene_cut
1:  subs  r7, r7, #1
    bmi   2f
    mov   r0, r6
    mov   r1, r5
    mov   r2, #BONE_MAX
    bl    mix_bone
    add   r6, r6, #48
    add   r5, r5, #48
    b     1b
@ Sending copies the pose into the model, but in some (+0xBA, the hero) the logic does it. Then it is done here, now
@ and again when everything is put back.
2:  ldrb  r0, [r9, #0xBA]
    cmp   r0, #0
    beq   9f
    ldr   r3, [r4, #POSE_N - DATA]
    cmp   r3, #POSES_MAX
    bhs   9f                    @ no room: this one stays whole
    ldr   r2, =POSES
    add   r2, r2, r3, lsl #3
    add   r3, r3, #1
    str   r3, [r4, #POSE_N - DATA]
    ldr   r0, [r9, #0xAC]
    mov   r1, r8
    stmia r2, {r0, r1}
    ldr   r12, =POSE_COPY
    blx   r12
9:  pop   {r5-r8, lr}
    bx    lr

@ r6, r5 = r7 bones of a scene's camera now and before. One of them far from where it was: a cut, CUT = 1. They are two
@ (where it is, where it looks) and each one alone may move little enough to pass for a movement of the other bones.
scene_cut:
    push  {r5-r8, lr}
1:  subs  r7, r7, #1
    bmi   3f
    mov   r0, r6
    mov   r1, r5
    mov   r2, #9
    mov   r3, #CAM_TURN
    bl    close
    bne   2f
    add   r0, r6, #36
    add   r1, r5, #36
    mov   r2, #3
    mov   r3, #CAM_MOVE
    bl    close
    bne   2f
    add   r6, r6, #48
    add   r5, r5, #48
    b     1b
2:  mov   r0, #1
    str   r0, [r4, #CUT - DATA]
3:  pop   {r5-r8, lr}
    bx    lr

@ r9 = camera: two blocks of 0xA0 at +4, index +0x144, +0x30 view (4x3), +0x60 projection (4x4). If it is in two
@ lists, the second time it is already halfway. Returns with Z set.
camera:
    push  {r5-r8, lr}
    ldr   r6, [r9, #0x144]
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
    mov   r2, #0xA0
    add   r1, r9, #4
    mla   r5, r2, r6, r1        @ last step's
    rsb   r0, r6, #1
    mla   r8, r2, r0, r1        @ this one's
    add   r0, r8, #0x30
    add   r1, r5, #0x30
    bl    mix_matrix
    cmp   r0, #0
    beq   9f                    @ a cut: keep the projection too
    add   r0, r8, #0x60
    add   r1, r5, #0x60
    mov   r2, #16
    bl    mix
9:  cmp   r0, r0
    pop   {r5-r8, lr}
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
    ldr   r2, =MOVE_MAX
mix_bone:                       @ r2 = largest move
    push  {r5-r7, lr}
    mov   r7, r2
    mov   r5, r0
    mov   r6, r1
    mov   r2, #12
    mov   r3, #0
    bl    close                 @ the same: most things do not move
    beq   2f
    mov   r0, r5
    mov   r1, r6
    mov   r2, #9
    ldr   r3, =TURN_MAX
    bl    close
    bne   1f
    add   r0, r5, #36
    add   r1, r6, #36
    mov   r2, #3
    mov   r3, r7
    bl    close
    bne   1f
    mov   r0, r5
    mov   r1, r6
    mov   r2, #12
    bl    mix
2:  mov   r0, #1
    pop   {r5-r7, lr}
    bx    lr
1:  mov   r0, #0
    pop   {r5-r7, lr}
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
    ldr   r5, =POSE_N
    ldr   r6, [r5]
    ldr   r4, =POSES
4:  subs  r6, r6, #1
    ldmgeia r4!, {r0, r1}
    ldrge r12, =POSE_COPY
    blxge r12
    cmp   r6, #0
    bgt   4b
    mov   r0, #0
    str   r0, [r5]
    pop   {r4-r6, lr}
    bx    lr
    .ltorg
