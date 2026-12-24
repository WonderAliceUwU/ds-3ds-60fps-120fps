@ Battles at 120 pictures a second (ARM, at 0x023D8000). Optional add-on to the 120 fps overworld codes.
@ The battle steps and draws 60 times a second in the original. Its logic is not touched: the main loop still
@ turns 60 times a second, and at 120 Hz each turn lasts two VBlanks. In its turn the battle draws the picture
@ half way between the previous step and the new one, and in the middle of the main loop's wait this cave draws
@ the new step itself. (No look-ahead: a step is shown half a turn later than at 60, as in the overworld.)
@ Entry points:
@  b_entry_draw  the field's draw entry (written by the codes over the overworld's entry_draw): puts b_loop in
@                the main loop, then goes on to entry_draw. Every battle is entered from the field.
@  b_loop        the main loop's wait: patches the battle overlay's draw block, shows the second picture
@  b_draw        replaces that draw block (last part of the battle effect main)
@ Interpolated: G3D camera (eye, target), animations of the stage and the field (sky, water), battle sprites
@ (MCSS: position, offset, scale, rotation, shadow), particles (position, rotation, scale) and the 2D sprites'
@ places on both screens. All are put back before the logic runs again.
@ Variables: BV, 0x023DA000 (zero until used)
.equ BV,       0x023DA000
.equ B_DREW,   0x00   @ the battle drew in this turn: the wait owes it the second picture
.equ B_MODE,   0x04   @ 1 = the last turn ran at 120 Hz
.equ B_DUR,    0x08   @ last draw, in scanlines
.equ B_STEP,   0x0C   @ particle step owed
.equ B_NP,     0x10   @ entries in PT
.equ B_MCSS,   0x14   @ the MCSS system drawn last
.equ B_HALF,   0x18   @ 1 while the half-way picture is drawn
.equ B_TURNS,  0x1C   @ counters for the tests: turns at 120 Hz, and second pictures drawn
.equ B_SECOND, 0x20
.equ LR,       0x023DA100   @ words to interpolate: address (0 = none), limit, previous value, this turn's value
.equ LR_MCSS,  16           @ entries per sprite
.equ MCSS_N,   16           @ sprites
.equ LR_CAM,   0x023DB100   @ the cameras' part
.equ CAM_N,    8
.equ LR_ANM,   0x023DB900   @ the stage's and the field's animations
.equ PT,       0x023D0000   @ particles: address, age, x y z, rotation, then this turn's x y z, rotation|scale...
.equ MENU,     0x023CC000   @ menu.s, first words: its three entry points
.equ PT_MAX,   600          @ 48 bytes each

b_entry_draw:
    push {r0, r1, r2, r3, r4, lr}
    ldr r4, =LOOP_SITE
    ldr r0, =b_loop
    sub r0, r0, r4
    sub r0, r0, #4
    mov r1, r0, lsr #12
    ldr r2, =0x7FF
    and r1, r1, r2
    orr r1, r1, #0xF000
    mov r0, r0, lsr #1
    and r0, r0, r2
    orr r0, r0, #0xE800
    orr r1, r1, r0, lsl #16
    ldr r0, [r4]
    cmp r0, r1
    strne r1, [r4]
    blne b_flush
    pop {r0, r1, r2, r3, r4, lr}
    ldr pc, =ENTRY_DRAW

@ r4 = patched address: clean the D line, drain the write buffer, invalidate the I line
b_flush:
    mov r0, #0
    mcr p15, 0, r4, c7, c10, 1
    mcr p15, 0, r0, c7, c10, 4
    mcr p15, 0, r4, c7, c5, 1
    bx lr

@ ---- the main loop's wait: r0, r1 = OS_WaitIrq's arguments ----
b_loop:
    push {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, lr}
    bl b_patch
    ldr r4, =BV
    ldr r0, [r4, #B_DREW]
    cmp r0, #0
    bne bl_battle
    str r0, [r4, #B_MODE]
    pop {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, lr}
    ldr pc, =LOOPEND
bl_battle:
@ optional add-on (menu.s): zero there without it
    ldr r7, =MENU
    ldr r8, [r7]
    cmp r8, #0
    movne lr, pc
    bxne r7
    mov r0, #0
    str r0, [r4, #B_DREW]
    ldr r5, =0x04FFFA80
    ldr r0, [r5]
    cmp r0, #2
    beq bl_on
@ no 120 Hz: the turn's picture was, or will be, the whole step
    bl b_step
    mov r0, #0
    str r0, [r4, #B_MODE]
    pop {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, lr}
    ldr pc, =OS_WAITIRQ
bl_on:
    str r0, [r5]
    ldr r6, [r4, #B_MODE]
    mov r0, #1
    str r0, [r4, #B_MODE]
@ did the turn run past its first VBlank? (the flag is cleared as each turn starts)
    ldr r0, =0x02FE3FF8
    ldr r0, [r0]
    tst r0, #1
    movne r6, #0
    mov r0, #0
    mov r1, #1
    bl b_waitirq
    bl b_clrvbl
@ No second picture in the first turn at 120 Hz (it has already drawn the whole step), nor after a turn that
@ ran late: its buffer swap is still pending, so a second draw would stall until the next VBlank and leave the
@ loop half a turn out of step for good. (VBlank tasks that check VCOUNT, such as the upload of a move's particle
@ textures, then never ran, and the battle waited for them forever.)
    cmp r6, #0
    beq bl_wait
    ldr r0, [r4, #B_TURNS]
    add r0, r0, #1
    str r0, [r4, #B_TURNS]
    cmp r8, #0
    bleq b_oam
    addne r12, r7, #4
    movne lr, pc
    bxne r12
    bl b_same
    cmp r0, #0
    beq bl_wait
@ fits before the next VBlank?
    bl b_vcount
    subs r0, r0, #192
    addlt r0, r0, #256
    addlt r0, r0, #7
    ldr r1, [r4, #B_DUR]
    add r0, r0, r1
    cmp r0, #255
    bge bl_wait
    bl b_block
    ldr r12, =SWAP
    blx r12
    ldr r0, [r4, #B_SECOND]
    add r0, r0, #1
    str r0, [r4, #B_SECOND]
bl_wait:
    bl b_step
    mov r0, #0
    mov r1, #1
    bl b_waitirq
    bl b_clrvbl
    cmp r8, #0
    addne r12, r7, #8
    movne lr, pc
    bxne r12
@ L+R+START+SELECT resets the game: back to 60 Hz now
    ldr r0, =0x04000130
    ldrh r0, [r0]
    ldr r1, =0x30C
    tst r0, r1
    moveq r0, #1
    streq r0, [r5]
    pop {r0, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, pc}

b_waitirq:
    ldr pc, =OS_WAITIRQ

@ 2D sprites (health bars, buttons, balls, cursor), in the first VBlank: the OAM still holds the previous step and
@ the game copies the new one from OAM_SHADOW in the second VBlank. The ones that only changed place go half way.
b_oam:
    push {r4, r5, r6, r7, lr}
    mov r4, #0x07000000
    ldr r5, =OAM_SHADOW
    ldr r7, =0xFE00FF00
    mov r6, #256
bo_l:
    ldr r0, [r4]
    ldr r1, [r5]
    cmp r0, r1
    beq bo_n
    eor r2, r0, r1
    tst r2, r7
    bne bo_n
    ldrh r2, [r4, #4]
    ldrh r3, [r5, #4]
    cmp r2, r3
    bne bo_n
@ dy: 8 bits, dx: 9 bits, both wrap
    sub r2, r1, r0
    mov r2, r2, lsl #24
    mov r2, r2, asr #25
    mov r3, r1, lsr #16
    sub r3, r3, r0, lsr #16
    mov r3, r3, lsl #23
    mov r3, r3, asr #24
    cmp r2, #24
    bgt bo_n
    cmn r2, #24
    blt bo_n
    cmp r3, #32
    bgt bo_n
    cmn r3, #32
    blt bo_n
    and r1, r0, r7
    add r2, r2, r0
    and r2, r2, #0xFF
    orr r1, r1, r2
    add r3, r3, r0, lsr #16
    mov r3, r3, lsl #23
    orr r1, r1, r3, lsr #7
    str r1, [r4]
bo_n:
    add r4, r4, #8
    add r5, r5, #8
    cmp r6, #129
    addeq r5, r5, #OAM_SHADOW_B-0x400
    subs r6, r6, #1
    bne bo_l
    pop {r4, r5, r6, r7, pc}

b_vcount:
    ldr r0, =0x04000006
    ldrh r0, [r0]
    bx lr

@ clear the VBlank bit of the IRQ check flags, with IRQs off
b_clrvbl:
    mrs r3, cpsr
    orr r2, r3, #0x80
    msr cpsr_c, r2
    ldr r0, =0x02FE3FF8
    ldr r1, [r0]
    bic r1, r1, #1
    str r1, [r0]
    msr cpsr_c, r3
    bx lr

@ the particles' step owed by b_draw
b_step:
    push {r4, lr}
    ldr r4, =BV
    ldr r0, [r4, #B_STEP]
    cmp r0, #0
    popeq {r4, pc}
    mov r0, #0
    str r0, [r4, #B_STEP]
    bl pt_log
    ldr r12, =PTC_CALC
    blx r12
    pop {r4, pc}

@ the battle overlay's draw block: "blx G3D_DRAW_Start / blx SetLookAt" -> "blx b_draw / pop {r3,r4,r5,pc}".
@ From the main loop, so never while an overlay is being loaded, and only over the original words.
b_patch:
    push {r4, lr}
    ldr r4, =BEW_SITE
    ldmia r4, {r0, r1}
    ldr r2, =BEW_ORIG0
    ldr r3, =BEW_ORIG1
    cmp r0, r2
    cmpeq r1, r3
    popne {r4, pc}
    ldr r0, =b_draw
    sub r0, r0, r4
    sub r0, r0, #4
    mov r1, r0, lsr #12
    ldr r2, =0x7FF
    and r1, r1, r2
    orr r1, r1, #0xF000
    mov r0, r0, lsr #1
    and r0, r0, r2
    orr r0, r0, #0xE800
    orr r0, r1, r0, lsl #16
    ldr r1, =0x46C0BD38
    stmia r4, {r0, r1}
    bl b_flush
    add r4, r4, #4
    bl b_flush
.if !HAS_ANIM
@ NNS anim format table: joint calc -> b_jnt (data word). In Black anim.s is already there
    ldr r0, =JNT_TABLE
    ldr r1, [r0]
    ldr r2, =JNT_CALC
    cmp r1, r2
    ldreq r1, =b_jnt
    streq r1, [r0]
.endif
    pop {r4, pc}

.if !HAS_ANIM
@ Joint animation at a fractional frame, only in the half-way picture: frames F and F+1 blended (scale, rotation
@ matrix, translation), as anim.s does in Black. r0 = result (0x58 bytes: flags, 21 words), r1 = anim object
@ (+0 frame, +8 resource, whose +4 is the number of frames), r2 = node
b_jnt:
    ldr r12, =BV
    ldr r12, [r12, #B_HALF]
    ldr r3, [r1]
    cmp r12, #0
    movsne r12, r3, lsl #20
    ldreq r12, =JNT_CALC
    bxeq r12
    push {r4, r5, r6, r7, r8, lr}
    sub sp, sp, #0x58
    mov r4, r0
    mov r5, r1
    mov r6, r2
    mov r7, r3
    mov r0, #0
bj_copy:
    ldr r1, [r4, r0]
    str r1, [sp, r0]
    add r0, r0, #4
    cmp r0, #0x58
    blt bj_copy
    mov r0, r4
    mov r1, r5
    mov r2, r6
    ldr r12, =JNT_CALC
    blx r12
    mov r8, r7, lsr #12
    add r8, r8, #1
    ldr r0, [r5, #8]
    ldrh r0, [r0, #4]
    cmp r8, r0
    bge bj_done
    mov r8, r8, lsl #12
    str r8, [r5]
    mov r0, sp
    mov r1, r5
    mov r2, r6
    ldr r12, =JNT_CALC
    blx r12
    str r7, [r5]
    ldr r0, [r4]
    ldr r1, [sp]
    cmp r0, r1
    bne bj_done
    mov r8, r7, lsl #20
    mov r8, r8, lsr #20
    mov r0, #4
bj_lerp:
    ldr r1, [r4, r0]
    ldr r2, [sp, r0]
    sub r2, r2, r1
    smull r2, r3, r8, r2
    mov r2, r2, lsr #12
    orr r2, r2, r3, lsl #20
    add r1, r1, r2
    str r1, [r4, r0]
    add r0, r0, #4
    cmp r0, #0x58
    blt bj_lerp
bj_done:
    add sp, sp, #0x58
    pop {r4, r5, r6, r7, r8, pc}
.endif

@ ---- the battle's own draw ----
b_draw:
    push {r4, r5, r6, lr}
    bl b_vcount
    mov r5, r0
    ldr r4, =BV
    ldr r6, [r4, #B_MODE]
    bl lr_build
    cmp r6, #0
    beq bd_go
    bl pt_mid
    bl lr_write
    bl b_cams
    mov r0, #1
    str r0, [r4, #B_HALF]
bd_go:
    bl b_block
    cmp r6, #0
    beq bd_done
    mov r0, #0
    str r0, [r4, #B_HALF]
    bl pt_back
    bl lr_back
    bl b_cams
bd_done:
    mov r0, #1
    str r0, [r4, #B_DREW]
    str r0, [r4, #B_STEP]
    bl b_vcount
    subs r0, r0, r5
    addlt r0, r0, #256
    addlt r0, r0, #7
@ (a draw that had to wait for a late buffer swap measures the wait: keep the last good value)
    cmp r0, #200
    strlt r0, [r4, #B_DUR]
    pop {r4, r5, r6, pc}

@ the draw block itself, without the particles' step
b_block:
    push {r4, lr}
    ldr r12, =DRAW_START
    blx r12
    ldr r12, =LOOKAT
    blx r12
    ldr r4, =BEW
    ldr r4, [r4]
    ldr r0, [r4, #BEW_STAGE]
    ldr r12, =STAGE_DRAW
    blx r12
    ldr r0, [r4, #BEW_FIELD]
    ldr r12, =FIELD_DRAW
    blx r12
    ldr r0, [r4, #BEW_MCSS]
    ldr r12, =MCSS_DRAW
    blx r12
    ldr r12, =PTC_COUNT
    blx r12
    cmp r0, #0
    ldrne r12, =PTC_DRAW
    blxne r12
    ldr r12, =DRAW_END
    blx r12
    pop {r4, pc}

@ load the battle camera into the 3D engine
b_cams:
    ldr r0, =BEW
    ldr r0, [r0]
    ldr r0, [r0, #BEW_CAMERA]
    ldr r0, [r0, #4]
    ldr pc, =CAM_LOAD

@ r0 = 1 if the battle's draw can be repeated: overlay in place, same sprites as in b_draw
b_same:
    push {r4, r5, r6, lr}
    ldr r0, =BEW_SITE
    ldr r0, [r0, #4]
    ldr r1, =0x46C0BD38
    cmp r0, r1
    bne bs_no
    ldr r0, =BEW
    ldr r0, [r0]
    cmp r0, #0
    beq bs_no
    ldr r4, [r0, #BEW_MCSS]
    ldr r1, =BV
    ldr r1, [r1, #B_MCSS]
    cmp r1, r4
    bne bs_no
    ldr r4, [r4, #4]
    ldr r5, [r4, #0x10]
    ldr r4, [r4, #0x14]
    cmp r5, #MCSS_N
    movgt r5, #MCSS_N
    ldr r6, =LR
bs_l:
    subs r5, r5, #1
    movmi r0, #1
    popmi {r4, r5, r6, pc}
    ldr r0, [r4], #4
    cmp r0, #0
    addne r0, r0, #0xE0
    ldr r1, [r6], #LR_MCSS*16
    cmp r0, r1
    beq bs_l
bs_no:
    mov r0, #0
    pop {r4, r5, r6, pc}

@ ---- the list of words ----
@ this turn's values. What they were in the previous turn stays as "previous" when the entry is the same word
lr_build:
    push {r4, r5, r6, r7, r8, lr}
    ldr r8, =BEW
    ldr r8, [r8]
    ldr r4, [r8, #BEW_MCSS]
    ldr r0, =BV
    str r4, [r0, #B_MCSS]
    ldr r4, [r4, #4]
    ldr r5, [r4, #0x10]
    ldr r4, [r4, #0x14]
    cmp r5, #MCSS_N
    movgt r5, #MCSS_N
    ldr r6, =LR
lb_m:
    subs r5, r5, #1
    bmi lb_cams
    ldr r0, [r4], #4
    ldr r1, =mcss_words
    bl lb_obj
    b lb_m
lb_cams:
    ldr r6, =LR_CAM
    ldr r0, [r8, #BEW_CAMERA]
    ldr r0, [r0, #4]
    ldr r1, =cam_words
    bl lb_obj
@ the particle systems' own cameras, if they are not the battle's
    ldr r7, [r8, #BEW_CAMERA]
    ldr r7, [r7, #4]
    ldr r4, =PTC_SYS
    ldr r4, [r4]
    mov r5, #0
    mov r8, #1
    cmp r4, #0
    beq lb_end
lb_s:
    ldr r0, [r4, r5, lsl #2]
    cmp r0, #0
    beq lb_sn
    ldr r0, [r0, #0x20]
    cmp r0, #0
    cmpne r0, r7
    beq lb_sn
    cmp r8, #CAM_N
    bge lb_sn
    ldr r1, =cam_words
    bl lb_obj
    add r8, r8, #1
lb_sn:
    add r5, r5, #1
    cmp r5, #16
    blt lb_s
lb_end:
@ no more cameras
    mov r0, #0
lb_z:
    cmp r8, #CAM_N
    bge lb_anims
    ldr r1, =cam_words
    bl lb_obj
    add r8, r8, #1
    b lb_z
@ animation frames (fx32) of the two stage models and the field model: half a frame back. The joint calc
@ blends between whole frames (jnt_wrap)
lb_anims:
    ldr r6, =LR_ANM
    mov r5, #LR_MCSS
    ldr r8, =BEW
    ldr r8, [r8]
    ldr r4, [r8, #BEW_STAGE]
    ldrh r7, [r4, #STAGE_NUM]
    ldr r0, [r4, #STAGE_OBJ]
    bl lb_model
    ldr r0, [r4, #STAGE_OBJ+4]
    bl lb_model
    ldr r4, [r8, #BEW_FIELD]
    ldr r7, [r4, #4]
    ldr r0, [r4, #0x18]
    bl lb_model
lb_az:
    subs r5, r5, #1
    popmi {r4, r5, r6, r7, r8, pc}
    mov r2, #0
    mov r3, #0
    bl lb_word
    b lb_az
@ r0 = model object (animations: a pointer at MODEL_ANMS), r7 = how many, r5 = entries left
lb_model:
    push {r4, r7, lr}
    cmp r0, #0
    popeq {r4, r7, pc}
    ldr r4, [r0, #MODEL_ANMS]
    cmp r4, #0
    popeq {r4, r7, pc}
lb_mo_l:
    subs r7, r7, #1
    popmi {r4, r7, pc}
    ldr r2, [r4], #4
    cmp r2, #0
    beq lb_mo_l
    subs r5, r5, #1
    movmi r5, #0
    popmi {r4, r7, pc}
    ldr r2, [r2, #4]
    mov r3, #0x1000
    bl lb_word
    b lb_mo_l

@ r2 = address (0 = none), r3 = limit, r6 = entry (moves to the next)
lb_word:
    push {r5, r7, lr}
    cmp r2, #0
    ldrne r1, [r2]
    moveq r1, #0
    ldmia r6, {r0, r5, r7, r12}
@ r12 = the value in the previous turn
    cmp r0, r2
    movne r12, r1
    stmia r6!, {r2, r3}
    stmia r6!, {r12}
    stmia r6!, {r1}
    pop {r5, r7, pc}

@ r0 = object (0 = none), r1 = its list of (offset, limit), r6 = first of its 16 entries (moves to the next 16)
lb_obj:
    push {r4, r5, r9, lr}
    mov r9, #LR_MCSS
    mov r4, r1
    mov r5, r0
lo_l:
    ldmia r4, {r2, r3}
    cmp r3, #0
    addne r4, r4, #8
    cmpne r5, #0
    moveq r2, #0
    addne r2, r2, r5
    bl lb_word
    subs r9, r9, #1
    bne lo_l
    pop {r4, r5, r9, pc}

@ half way, unless the change is a jump. A negative limit = not a quantity: the previous value
lr_write:
    push {r4, r5, lr}
    ldr r4, =LR
    ldr r5, =(MCSS_N+CAM_N+1)*LR_MCSS
lw_l:
    ldmia r4!, {r0, r1, r2, r3}
    cmp r0, #0
    beq lw_n
    cmp r1, #0
    strlt r2, [r0]
    blt lw_n
    subs r3, r3, r2
    rsbmi r12, r3, #0
    movpl r12, r3
    cmp r12, r1
    addle r2, r2, r3, asr #1
    strle r2, [r0]
lw_n:
    subs r5, r5, #1
    bne lw_l
    pop {r4, r5, pc}

lr_back:
    push {r4, r5, lr}
    ldr r4, =LR
    ldr r5, =(MCSS_N+CAM_N+1)*LR_MCSS
lk_l:
    ldmia r4!, {r0, r1, r2, r3}
    cmp r0, #0
    strne r3, [r0]
    subs r5, r5, #1
    bne lk_l
    pop {r4, r5, pc}

@ ---- particles ----
@ just before their step: where each one is. All systems, all emitters, both lists (particles and children).
pt_log:
    push {r4, r5, r6, r7, r8, r9, r10, lr}
    mov r10, #0
    ldr r9, =PT
    ldr r4, =PTC_SYS
    ldr r4, [r4]
    cmp r4, #0
    beq pl_end
    mov r5, #0
pl_s:
    ldr r6, [r4, r5, lsl #2]
    cmp r6, #0
    beq pl_sn
    ldr r6, [r6]
    cmp r6, #0
    beq pl_sn
    ldr r6, [r6, #4]
pl_e:
    cmp r6, #0
    beq pl_sn
    ldr r7, [r6, #8]
    bl pl_list
    ldr r7, [r6, #0x14]
    bl pl_list
    ldr r6, [r6]
    b pl_e
pl_sn:
    add r5, r5, #1
    cmp r5, #16
    blt pl_s
pl_end:
    ldr r0, =BV
    str r10, [r0, #B_NP]
    pop {r4, r5, r6, r7, r8, r9, r10, pc}
pl_list:
    cmp r7, #0
    bxeq lr
    ldr r0, =PT_MAX
    cmp r10, r0
    bxge lr
    ldrh r1, [r7, #0x26]
    stmia r9!, {r7}
    stmia r9!, {r1}
    ldr r0, [r7, #8]
    ldr r1, [r7, #0x38]
    add r0, r0, r1
    ldr r1, [r7, #0xC]
    ldr r2, [r7, #0x3C]
    add r1, r1, r2
    ldr r2, [r7, #0x10]
    ldr r3, [r7, #0x40]
    add r2, r2, r3
    ldrh r3, [r7, #0x20]
    ldrh r12, [r7, #0x34]
    orr r3, r3, r12, lsl #16
    stmia r9!, {r0, r1, r2, r3}
    add r9, r9, #24
    add r10, r10, #1
    ldr r7, [r7]
    b pl_list

@ the ones that took that step and are still alive: half way
pt_mid:
    push {r4, r5, r6, r7, r8, lr}
    ldr r4, =PT
    ldr r5, =BV
    ldr r5, [r5, #B_NP]
pm_l:
    subs r5, r5, #1
    popmi {r4, r5, r6, r7, r8, pc}
    ldmia r4, {r6, r7}
    ldrh r0, [r6, #0x26]
    ldrh r1, [r6, #0x24]
    add r7, r7, #1
    cmp r0, r7
    bne pm_no
    cmp r0, r1
    bhi pm_no
    ldr r0, [r6, #8]
    ldr r1, [r6, #0xC]
    ldr r2, [r6, #0x10]
    ldrh r3, [r6, #0x20]
    ldrh r12, [r6, #0x34]
    orr r3, r3, r12, lsl #16
    add r12, r4, #24
    stmia r12, {r0, r1, r2, r3}
    mov r7, #0
    str r7, [r4, #40]
@ x, y, z: jumps stay whole
    add r8, r6, #8
pm_x:
    ldr r0, [r8, r7]
    ldr r1, [r8, r7]
    add r2, r8, #0x30
    ldr r2, [r2, r7]
    add r2, r2, r1
    add r3, r4, #8
    ldr r3, [r3, r7]
    subs r3, r3, r2
    rsbmi r12, r3, #0
    movpl r12, r3
    cmp r12, #0x8000
    addle r0, r0, r3, asr #1
    strle r0, [r8, r7]
    add r7, r7, #4
    cmp r7, #12
    blt pm_x
@ rotation (wraps) and scale
    ldrh r0, [r6, #0x20]
    ldrh r1, [r4, #20]
    sub r1, r1, r0
    mov r1, r1, lsl #16
    add r0, r0, r1, asr #17
    strh r0, [r6, #0x20]
    ldrsh r0, [r6, #0x34]
    ldrsh r1, [r4, #22]
    add r0, r0, r1
    mov r0, r0, asr #1
    strh r0, [r6, #0x34]
    mov r0, #1
    str r0, [r4, #40]
    add r4, r4, #48
    b pm_l
pm_no:
    mov r0, #0
    str r0, [r4, #40]
    add r4, r4, #48
    b pm_l

pt_back:
    push {r4, r5, r6, lr}
    ldr r4, =PT
    ldr r5, =BV
    ldr r5, [r5, #B_NP]
pb_l:
    subs r5, r5, #1
    popmi {r4, r5, r6, pc}
    ldr r0, [r4, #40]
    cmp r0, #0
    beq pb_n
    ldr r6, [r4]
    add r12, r4, #24
    ldmia r12, {r0, r1, r2, r3}
    str r0, [r6, #8]
    str r1, [r6, #0xC]
    str r2, [r6, #0x10]
    strh r3, [r6, #0x20]
    mov r3, r3, lsr #16
    strh r3, [r6, #0x34]
pb_n:
    add r4, r4, #48
    b pb_l

@ (offset, largest change in one step that is a movement and not a jump), 0 0 = end
mcss_words:
    .word 0xE0, 0x4000, 0xE4, 0x4000, 0xE8, 0x4000            @ position
    .word 0xEC, 0x8000, 0xF0, 0x8000                          @ scale
    .word 0x100, 0x2000000                                    @ rotation
    .word 0x11C, 0x4000, 0x120, 0x4000, 0x124, 0x4000         @ offset
    .word 0x128, 0x1000, 0x12C, 0x1000                        @ offset / shadow scale
    .word 0x17C, 0x4000, 0x180, 0x4000, 0x184, 0x4000         @ shadow offset
    .word 0x140, -1       @ flags (hidden, alpha...): the palettes on screen are still the previous step's
    .word 0, 0
cam_words:
    .word 0x20, 0x4000, 0x24, 0x4000, 0x28, 0x4000            @ eye
    .word 0x38, 0x4000, 0x3C, 0x4000, 0x40, 0x4000            @ target
    .word 0, 0
    .ltorg
