@ Spider-Man 3: smooth poses for the baked character models (the hero, the enemies, the bosses).
@
@ Their animations are streamed from the card: one whole pose per original step (30 a second), with a
@ quaternion (4 halfwords, 1.12) and a position (3 words) for each bone in model space, then the scales.
@ The layer update 0x0205B2E4 asks for the pose of the current time and, one step later, applies it with
@ 0x020584E0. At 60 and 120 the body moved every step and the pose only every 2nd or 4th.
@
@ Here each layer keeps the last two poses. When a new one arrives it is reached in the n steps of an
@ original one, 1/n more in each, so the last of them shows it exactly, at the moment the original does:
@ pictures at whole original steps are the same and nothing reads ahead. Loop ends and animation changes
@ need nothing special (they are one more pose), except a turn of the body of more than about 100 degrees in one
@ pose: that is a cut, and the old pose is held as in the original. Animation time, and with it the hit
@ events, is not touched.
.equ POSES,     0x023D7000      @ slots, then the blended pose, in free memory like the caves'
.equ POSE_MAX,  0x500           @ the largest of the game's 11 models is 0x4EC
.equ SLOTS,     12
.equ S_LAYER,   0
.equ S_DEF,     4
.equ S_ID,      8               @ file offset of the newest pose
.equ S_K,       12              @ steps since it arrived
.equ S_LAST,    16              @ G of the last use
.equ S_WHICH,   20              @ which buffer holds it
.equ S_BUF,     32
.equ SLOT_SIZE, S_BUF + 2 * POSE_MAX
.equ POSE_OUT,  POSES + SLOTS * SLOT_SIZE
.equ APPLY,     0x020584E0

@ Site 0x0205B4AC (was `bl 0x020584E0`): r0 = model, r1 = where the matrices go, r2 = the pose, r3 = its size,
@ r10 = layer, [sp, #4] = offset of the pose in the file.
pose_blend:
    getsh r12
    cmp   r12, #0               @ 1 step per original one: as in the original
    beq   apply_ip
    cmp   r3, #POSE_MAX         @ too large: none is
    bhi   apply_ip
    push  {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr   r11, [sp, #56]        @ pose offset
    ldr   r9, =G
    ldr   r9, [r9]
    mov   r8, #1
    lsl   r8, r8, r12           @ n
    ldr   r4, =POSES
    mov   r5, #SLOTS
    mov   r6, r4                @ oldest slot
    ldr   r7, [r4, #S_LAST]
1:  ldr   lr, [r4, #S_LAYER]
    cmp   lr, r10
    beq   2f
    ldr   lr, [r4, #S_LAST]
    cmp   lr, r7
    movlt r7, lr
    movlt r6, r4
    add   r4, r4, #SLOT_SIZE & 0xFF00
    add   r4, r4, #SLOT_SIZE & 0xFF
    subs  r5, r5, #1
    bne   1b
    mov   r4, r6                @ a new layer: take the oldest slot
    b     3f
2:  ldr   lr, [r4, #S_DEF]
    cmp   lr, r0
    bne   3f
    ldr   lr, [r4, #S_LAST]
    sub   lr, r9, lr
    cmp   lr, r8, lsl #1        @ not updated for 2 original steps: its last pose is not the previous one
    bls   4f
3:  str   r10, [r4, #S_LAYER]
    str   r0, [r4, #S_DEF]
    mov   r5, r8                @ nothing to blend with: shown at once
    b     5f
4:  ldr   lr, [r4, #S_ID]
    cmp   lr, r11
    movne r5, #1                @ a new pose
    bne   5f
    ldr   r5, [r4, #S_K]        @ the same one: one step closer
    add   r5, r5, #1
    cmp   r5, r8
    movgt r5, r8
    b     7f
5:  str   r11, [r4, #S_ID]
    ldr   r6, [r4, #S_WHICH]
    eor   r6, r6, #1
    str   r6, [r4, #S_WHICH]
    add   r7, r4, #S_BUF
    cmp   r6, #0
    addne r7, r7, #POSE_MAX
    str   r9, [r4, #S_LAST]
    str   r5, [r4, #S_K]
    push  {r4, r5, r8, r12}
6:  ldm   r2!, {r4, r5, r6, r8, r9, r10, r11, r12}
    stm   r7!, {r4, r5, r6, r8, r9, r10, r11, r12}
    subs  r3, r3, #32
    bgt   6b
    pop   {r4, r5, r8, r12}
    b     8f
7:  str   r9, [r4, #S_LAST]
    str   r5, [r4, #S_K]
8:  cmp   r5, r8
    bge   9f                    @ whole: the pose itself
    rsb   r12, r12, #2
    lsl   r9, r5, r12           @ weight of the new pose in quarters (1, 2, 3)
    ldr   r6, [r4, #S_WHICH]
    add   r3, r4, #S_BUF        @ r2 = previous pose, r3 = new one
    add   r2, r3, #POSE_MAX
    cmp   r6, #0
    movne r3, r2
    subne r2, r2, #POSE_MAX
    bl    blend
    str   r0, [sp, #8]
9:  pop   {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, lr}
apply_ip:
    ldr   r12, =APPLY
    bx    r12
    .ltorg

@ r0 = model, r2 = previous pose, r3 = new one, r9 = weight in quarters. Returns r0 = the pose to show.
blend:
    push  {r0, r2, lr}
    ldr   r12, [r0, #4]         @ bones
    ldr   lr, =POSE_OUT
    mov   r10, #0               @ first bone: test for a cut
1:  ldrsh r4, [r2], #2
    ldrsh r5, [r2], #2
    ldrsh r6, [r2], #2
    ldrsh r7, [r2], #2
    ldrsh r0, [r3], #2
    ldrsh r1, [r3], #2
    ldrsh r8, [r3], #2
    ldrsh r11, [r3], #2
    push  {r12, lr}
    mul   r12, r4, r0
    mla   r12, r5, r1, r12
    mla   r12, r6, r8, r12
    mla   r12, r7, r11, r12
    cmp   r10, #0
    bne   2f
    mov   r10, #1
    eor   lr, r12, r12, asr #31
    cmp   lr, #0xA40000         @ |cos(angle / 2)| < 0.64
    poplt {r12, lr}
    poplt {r0, r2, lr}
    movlt r0, r2                @ a cut: hold the previous pose
    bxlt  lr
2:  cmp   r12, #0               @ q and -q are the same turn: take the short way
    rsblt r0, r0, #0
    rsblt r1, r1, #0
    rsblt r8, r8, #0
    rsblt r11, r11, #0
    sub   r0, r0, r4
    sub   r1, r1, r5
    sub   r8, r8, r6
    sub   r11, r11, r7
    mul   r12, r0, r9
    add   r4, r4, r12, asr #2
    mul   r12, r1, r9
    add   r5, r5, r12, asr #2
    mul   r12, r8, r9
    add   r6, r6, r12, asr #2
    mul   r12, r11, r9
    add   r7, r7, r12, asr #2
    mul   r12, r4, r4           @ back to length 1: times (3 - |q|^2) / 2
    mla   r12, r5, r5, r12
    mla   r12, r6, r6, r12
    mla   r12, r7, r7, r12
    mov   r12, r12, asr #12
    rsb   r12, r12, #0x3000
    mul   r0, r4, r12
    mul   r1, r5, r12
    mul   r8, r6, r12
    mul   r11, r7, r12
    pop   {r12, lr}
    mov   r0, r0, asr #13
    strh  r0, [lr], #2
    mov   r1, r1, asr #13
    strh  r1, [lr], #2
    mov   r8, r8, asr #13
    strh  r8, [lr], #2
    mov   r11, r11, asr #13
    strh  r11, [lr], #2
    subs  r12, r12, #1
    bne   1b
    ldr   r0, [sp]
    ldr   r12, [r0, #8]         @ positions and scales: straight lines
    ldr   r0, [r0, #12]
    adds  r12, r12, r0
    beq   4f
3:  ldm   r2!, {r4, r5, r6}
    ldm   r3!, {r7, r8, r10}
    sub   r7, r7, r4
    sub   r8, r8, r5
    sub   r10, r10, r6
    mul   r0, r7, r9
    add   r4, r4, r0, asr #2
    mul   r0, r8, r9
    add   r5, r5, r0, asr #2
    mul   r0, r10, r9
    add   r6, r6, r0, asr #2
    stm   lr!, {r4, r5, r6}
    subs  r12, r12, #1
    bne   3b
4:  pop   {r0, r2, lr}
    ldr   r0, =POSE_OUT
    bx    lr
    .ltorg
