@ Bones of the characters. Their animation writes one 3x3 matrix and a move per bone straight into the model, every
@ step, with no second buffer: the last step's are kept in POOL just before that.
@
@ A model: +0x38 bones, +0x3C offset of a table of offsets to each bone: u16 copies, u16 flags (1: rotation, 9 words,
@ 2 and 8: move, 3, 4: scale, 3), then the offset of each copy, all from the bone.

@ Site 0x02096D0C: `bl POSE_EVAL` (r0 = animation, r1 = model, r2 = time)
pose_note:
    push  {r0-r2, r4-r7, lr}
    ldr   r4, =DATA
    ldr   r3, [r4, #MODE - DATA]
    cmp   r3, #2
    bne   9f
    ldr   r5, [r4, #POSE_N - DATA]
    ldr   r6, =POSES
    mov   r7, r5
1:  subs  r7, r7, #1            @ posed twice in a step: the first time counts
    bmi   2f
    ldr   r3, [r6], #8
    cmp   r3, r1
    beq   9f
    b     1b
2:  cmp   r5, #POSES_MAX
    bge   9f
    ldr   r0, [r4, #POSE_P - DATA]
    ldr   r3, [r1, #0x38]       @ room for all its bones, at most 15 words each
    rsb   r3, r3, r3, lsl #4
    add   r3, r0, r3, lsl #2
    ldr   r2, =POOL_END
    cmp   r3, r2
    bhi   9f
    str   r1, [r6]
    str   r0, [r6, #4]
    add   r5, r5, #1
    str   r5, [r4, #POSE_N - DATA]
    mov   r5, r0
    mov   r0, r1
    adr   r1, bone_keep
    bl    each_bone
    str   r5, [r4, #POSE_P - DATA]
9:  pop   {r0-r2, r4-r7, lr}
    ldr   r12, =POSE_EVAL
    bx    r12

@ Calls r1 for each bone of model r0 with r0 = the first copy, r2 = words, r3 = bone, r5 = the caller's pointer.
@ The callee keeps r4, r6-r11.
each_bone:
    push  {r4, r6-r9, lr}
    mov   r6, r0
    mov   r9, r1
    ldr   r7, [r6, #0x38]
    ldr   r8, [r6, #0x3C]
    add   r8, r8, r6
1:  subs  r7, r7, #1
    bmi   2f
    ldr   r3, [r8], #4
    cmp   r3, #0
    beq   1b
    add   r3, r3, r6
    ldrh  r1, [r3, #2]
    mov   r2, #0
    tst   r1, #1
    addne r2, r2, #9
    tst   r1, #10
    addne r2, r2, #3
    tst   r1, #4
    addne r2, r2, #3
    ldr   r0, [r3, #4]
    cmp   r2, #0
    cmpne r0, #0
    beq   1b
    add   r0, r0, r3
    blx   r9
    b     1b
2:  pop   {r4, r6-r9, lr}
    bx    lr

bone_keep:
1:  ldr   r1, [r0], #4
    str   r1, [r5], #4
    subs  r2, r2, #1
    bne   1b
    bx    lr

@ The bone halfway, in every copy, POOL gets the whole one.
bone_blend:
    push  {r4, r6-r8, lr}
    mov   r6, r0
    mov   r7, r2
    mov   r8, r3
    mov   r1, r5
    ldr   r3, =TURN_MAX
    bl    close
    movne r4, #0
    moveq r4, #1
    mov   r0, r6
    mov   r2, r7
1:  ldr   r1, [r0]
    ldr   r3, [r5]
    str   r1, [r5], #4
    cmp   r4, #0
    subne r1, r1, r3
    addne r1, r3, r1, asr #1
    str   r1, [r0], #4
    subs  r2, r2, #1
    bne   1b
    b     bone_copies

bone_back:
    push  {r4, r6-r8, lr}
    mov   r6, r0
    mov   r7, r2
    mov   r8, r3
1:  ldr   r1, [r5], #4
    str   r1, [r0], #4
    subs  r2, r2, #1
    bne   1b
@ r6 = first copy, r7 = words, r8 = bone
bone_copies:
    ldrh  r4, [r8]
    add   r3, r8, #8
1:  subs  r4, r4, #1
    ble   3f
    ldr   r0, [r3], #4
    add   r0, r0, r8
    mov   r1, r6
    mov   r2, r7
2:  ldr   r12, [r1], #4
    str   r12, [r0], #4
    subs  r2, r2, #1
    bne   2b
    b     1b
3:  pop   {r4, r6-r8, lr}
    bx    lr

@ r0 = model of an instance in the draw lists, r4 = DATA. Only what is drawn is touched: the logic may free a model
@ after posing it, and its memory is something else by now. The size of its bones has to be the one noted, too.
pose_blend:
    push  {r5-r9, lr}
    mov   r9, r0
    ldr   r5, [r4, #POSE_N - DATA]
    ldr   r6, =POSES
1:  subs  r5, r5, #1
    bmi   9f
    ldr   r1, [r6], #8
    cmp   r1, r9
    bne   1b
    ldr   r7, [r6, #-4]
    tst   r7, #1                @ shared by two instances: once
    bne   9f
    cmp   r5, #0
    ldrne r8, [r6, #4]
    ldreq r8, [r4, #POSE_P - DATA]
    bic   r8, r8, #1
    mov   r5, r7
    adr   r1, bone_count
    bl    each_bone
    cmp   r5, r8
    bne   9f
    orr   r0, r7, #1
    str   r0, [r6, #-4]
    mov   r5, r7
    mov   r0, r9
    adr   r1, bone_blend
    bl    each_bone
9:  pop   {r5-r9, lr}
    bx    lr

bone_count:
    add   r5, r5, r2, lsl #2
    bx    lr

poses_restore:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r7, [r4, #POSE_N - DATA]
    ldr   r6, =POSES
1:  subs  r7, r7, #1
    bmi   2f
    ldmia r6!, {r0, r5}
    tst   r5, #1
    beq   1b
    bic   r5, r5, #1
    adr   r1, bone_back
    bl    each_bone
    b     1b
2:  pop   {r4-r8, lr}
    bx    lr
    .ltorg
