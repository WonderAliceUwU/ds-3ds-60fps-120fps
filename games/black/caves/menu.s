@ Menus, dialogs, title and the 2D layers of every scene at 120 pictures a second (ARM, at 0x023CC000). Optional
@ add-on to the 120 fps overworld codes of Black and White 2.
@ Nothing of the logic is touched: the main loop still turns 60 times a second and at 120 Hz a turn lasts two VBlanks,
@ A and B. The game's own VBlank work (OAM, scroll registers, tiles, palettes, fades) runs after B, as in the
@ original. At A this cave shows the 2D sprites and the scroll, rotation and size of the layers half way between the
@ picture on screen and the one that B will bring. Then it all goes back to what the game expects.
@ Entry points:
@  m_loop   main loop's wait, in the turns where neither the field nor a battle drew
@  m_swap   main loop's 3D buffer swap: in those same turns it goes after A, so the 3D picture appears at B with the 2D
@  m_tasks  main loop's call to that VBlank work
@  m_vbl    the game's VBlank interrupt: counts them
@  m_set    middle of the library's function that sets a layer's place: at 120 Hz the register waits for A and B
@  M_TOP, M_MID, M_END (first words of the cave): called by the waits of field.s and battle.s in their turns
.equ MV,       0x023CE000   @ variables, zero until used
.equ M_MODE,   0x00         @ 1 = running at 120 Hz
.equ M_DEFER,  0x04         @ a 3D swap is waiting for A
.equ M_CHG,    0x08         @ sprites changed in OUT
.equ M_READY,  0x0C         @ OUT and the layers' halves belong to this turn
.equ M_PEND,   0x10         @ layers whose register write was put off, one bit each
.equ M_A,      0x14         @ counters for the tests: turns, pictures at A
.equ M_TURNS,  0x18
.equ M_V,      0x1C         @ VBlanks (m_vbl)
.equ M_T0,     0x20         @ M_V at the end of the last turn
.equ M_TASKS,  0x24         @ 1 = inside the game's VBlank work
.equ M_MB,     0x28         @ main and sub brightness, last turn (value), and the ones to put back (+8)
.equ MV_MB,    0x023CE028
.equ BGT,      0x023CE100   @ 8 layers x 64: 7 values shown now, 7 last changes, flag, -
.equ BGH,      0x023CE300   @ 8 layers x 32: 7 values half way
.equ PS,       0x023CE400   @ the game's copy of the OAM as it was sent last (2 x 0x400)
.equ OUT,      0x023CEC00   @ OAM for A
.equ SAV,      0x023CF400   @ OAM on screen now
.equ DLT,      0x023CFC00   @ last change of each sprite of the game's copy: 256 words, y | x << 16
.equ DLN,      0x023CDC00   @ the same, being written
.equ FIELD_RAN, 0x023DFC70
.equ BATTLE_DREW, 0x023DA000
.equ NEAR,     8            @ pixels: a smaller change always goes half way, a bigger one only if it was moving already

    b m_top
    b m_mid
    b m_end

@ ---- the main loop's wait in all other turns: r0, r1 = OS_WaitIrq's arguments ----
m_loop:
    ldr r2, =FIELD_RAN
    ldr r2, [r2]
    cmp r2, #0
    ldrne pc, =LOOPEND
m_loop2:
    push {r4, r5, r6, lr}
    ldr r4, =MV
    ldr r5, =0x04FFFA80
    ldr r2, [r5]
    cmp r2, #2
    beq ml_on
    push {r0, r1}
    mov r0, #0
    str r0, [r4, #M_MODE]
    str r0, [r4, #M_READY]
    bl m_end
    bl m_flush
    pop {r0, r1}
    pop {r4, r5, r6, lr}
    ldr pc, =OS_WAITIRQ
ml_on:
    str r2, [r5]
    ldr r6, [r4, #M_MODE]
    bl m_calc
    mov r0, #1
    str r0, [r4, #M_MODE]
    cmp r6, #0
    beq ml_b
@ VBlanks since the last turn ended: an odd number = ran past A, only B is left. (Not the IRQ check flag: some menus
@ set it themselves in their VBlank work.) So a slow turn ends at the VBlank where the original would end it
    ldr r0, [r4, #M_V]
    ldr r1, [r4, #M_T0]
    sub r0, r0, r1
    tst r0, #1
    bne ml_b
    mov r0, #1
    mov r1, #1
    bl m_waitirq
    bl m_clrvbl
    bl m_mid
ml_b:
    bl m_flush
    mov r0, #1                  @ the flag may be set from before
    mov r1, #1
    bl m_waitirq
    bl m_clrvbl
    bl m_end
    ldr r0, [r4, #M_TURNS]
    add r0, r0, #1
    str r0, [r4, #M_TURNS]
@ L+R+START+SELECT resets the game: back to 60 Hz now
    ldr r0, =0x04000130
    ldrh r0, [r0]
    ldr r1, =0x30C
    tst r0, r1
    moveq r0, #1
    streq r0, [r5]
    pop {r4, r5, r6, pc}

m_waitirq:
    ldr pc, =OS_WAITIRQ

@ clear the VBlank bit of the IRQ check flags, with IRQs off
m_clrvbl:
    mrs r3, cpsr
    orr r2, r3, #0x80
    msr cpsr_c, r2
    ldr r0, =0x02FE3FF8
    ldr r1, [r0]
    bic r1, r1, #1
    str r1, [r0]
    msr cpsr_c, r3
    bx lr

@ in the VBlank interrupt, instead of its call to VBL_FN
m_vbl:
    ldr r0, =MV
    ldr r1, [r0, #M_V]
    add r1, r1, #1
    str r1, [r0, #M_V]
    ldr pc, =VBL_FN

@ main loop: its call to TASKS (the VBlank work), after the wait
m_tasks:
    push {r4, lr}
    ldr r4, =MV
    mov r0, #1
    str r0, [r4, #M_TASKS]
    ldr r12, =TASKS
    mov lr, pc
    bx r12
    mov r0, #0
    str r0, [r4, #M_TASKS]
    pop {r4, pc}

@ the 3D swap that was waiting
m_flush:
    ldr r0, =MV
    ldr r1, [r0, #M_DEFER]
    cmp r1, #0
    bxeq lr
    mov r1, #0
    str r1, [r0, #M_DEFER]
    ldr r12, =SWAP
    bx r12

@ the main loop's call to SWAP
m_swap:
    ldr r0, =MV
    ldr r1, [r0, #M_MODE]
    ldr r2, =FIELD_RAN
    ldr r2, [r2]
    ldr r3, =BATTLE_DREW
    ldr r3, [r3]
    cmp r1, #1
    orrseq r2, r2, r3
    ldrne r12, =SWAP
    bxne r12
    str r1, [r0, #M_DEFER]
    bx lr

@ ---- in a turn of the field or of a battle ----
@ before their wait. Turns where the field did not run (its wait is also the way out of a battle's) are m_loop's
m_top:
    ldr r2, =FIELD_RAN
    ldr r2, [r2]
    ldr r3, =BATTLE_DREW
    ldr r3, [r3]
    orrs r2, r2, r3
    popeq {lr}                  @ (the wait's own return address, saved by field.s)
    beq m_loop2
    push {r0, r1, r4, lr}
    ldr r4, =MV
    ldr r0, =0x04FFFA80
    ldr r0, [r0]
    cmp r0, #2
    moveq r0, #1
    movne r0, #0
    str r0, [r4, #M_MODE]
    bleq m_calc
    pop {r0, r1, r4, lr}
    bx lr

@ ---- A: everything half way ----
m_mid:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r4, =MV
    ldr r0, [r4, #M_READY]
    cmp r0, #1
    bne mm_end
    mov r0, #2
    str r0, [r4, #M_READY]
    ldr r0, [r4, #M_A]
    add r0, r0, #1
    str r0, [r4, #M_A]
    ldr r0, [r4, #M_CHG]
    cmp r0, #0
    ldrne r0, =OUT
    blne oam_put
    mov r7, #0
mm_l:
    mov r0, r7
    mov r1, #1
    bl bg_put
    add r7, r7, #1
    cmp r7, #8
    blt mm_l
    bl mb_mid
mm_end:
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ ---- B: back to what the game expects, before its own VBlank work ----
m_end:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r4, =MV
    ldr r0, [r4, #M_V]
    str r0, [r4, #M_T0]
    ldr r5, [r4, #M_READY]
    mov r0, #0
    str r0, [r4, #M_READY]
    cmp r5, #2
    bne me_bg
    ldr r0, [r4, #M_CHG]
    cmp r0, #0
    ldrne r0, =SAV
    blne oam_put
    bl mb_back
me_bg:
    ldr r8, [r4, #M_PEND]
    mov r0, #0
    str r0, [r4, #M_PEND]
    mov r7, #0
me_l:
    ldr r1, =BGT
    add r1, r1, r7, lsl #6
    ldr r1, [r1, #56]
    cmp r5, #2
    movne r1, #0
    mov r2, #1
    tst r8, r2, lsl r7
    cmpeq r1, #0
    movne r0, r7
    movne r1, #0
    blne bg_put
    add r7, r7, #1
    cmp r7, #8
    blt me_l
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ r0 = 2 x 0x400 bytes for the OAM
oam_put:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    mov r12, #0x07000000
    mov r11, #64
op_l:
    ldmia r0!, {r1, r2, r3, r4, r5, r6, r7, r8}
    stmia r12!, {r1, r2, r3, r4, r5, r6, r7, r8}
    subs r11, r11, #1
    bne op_l
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ ---- layers ----
@ values of a layer in the library's work, from its entry: x, y, angle, scale x, y, centre x, y
@ r0 = layer, r1 = 1: show the half (if it has one), 0: show the work's own values
bg_put:
    push {r4, r5, r6, r7, r8, lr}
    sub sp, sp, #28
    mov r4, r0
    bl bg_work
    cmp r5, #0
    beq bp_end
    cmp r1, #0
    beq bp_go
    ldr r2, =BGT
    add r2, r2, r4, lsl #6
    ldr r2, [r2, #56]
    cmp r2, #0
    beq bp_end
    mov r8, r1
    mov r0, sp
    bl bg_get
    ldr r0, =BGH
    add r0, r0, r4, lsl #5
    bl bg_store
    mov r0, r4
    bl bg_hw
    mov r0, sp
    bl bg_store
    b bp_end
bp_go:
    mov r0, r4
    bl bg_hw
bp_end:
    add sp, sp, #28
    pop {r4, r5, r6, r7, r8, pc}

@ r0 = layer -> r5 = its entry (0 = the library is not running). Keeps r1
bg_work:
    ldr r5, =BGW
    ldr r5, [r5]
    cmp r5, #0
    bxeq lr
    add r5, r5, #8
    mov r2, #0x2C
    mla r5, r0, r2, r5
    bx lr

@ r5 = entry, r0 = 7 words
bg_get:
    ldr r2, [r5, #0xC]
    ldr r3, [r5, #0x10]
    ldrh r12, [r5, #0x18]
    stmia r0, {r2, r3, r12}
    ldr r2, [r5, #0x1C]
    ldr r3, [r5, #0x20]
    str r2, [r0, #12]
    str r3, [r0, #16]
    ldr r2, [r5, #0x24]
    ldr r3, [r5, #0x28]
    str r2, [r0, #20]
    str r3, [r0, #24]
    bx lr
bg_store:
    ldmia r0, {r2, r3, r12}
    str r2, [r5, #0xC]
    str r3, [r5, #0x10]
    strh r12, [r5, #0x18]
    ldr r2, [r0, #12]
    ldr r3, [r0, #16]
    str r2, [r5, #0x1C]
    str r3, [r5, #0x20]
    ldr r2, [r0, #20]
    ldr r3, [r0, #24]
    str r2, [r5, #0x24]
    str r3, [r5, #0x28]
    bx lr

@ ---- fades by brightness ----
@ The game works out each level in the VBlank work itself, too late for A. They are straight ramps: A gets half a step
@ more of the last change, never past the ends, and only if that is a whole level (the level is -16 to 16)
mb_mid:
    push {r4, r5, r6, r7, lr}
    ldr r4, =MV_MB
    ldr r5, =0x0400006C
    mov r7, #2
mb_l:
    bl mb_get
    ldr r1, [r4]                @ the level before
    str r0, [r4, #8]
    sub r1, r0, r1
    cmp r1, #0
    addlt r1, r1, #1
    movs r1, r1, asr #1
    beq mb_n
    cmp r1, #4
    cmple r0, #15
    bgt mb_n
    cmn r1, #4
    cmnge r0, #15
    blt mb_n
    add r1, r1, r0
    teq r0, r1                  @ through 0: stop there
    movmi r1, #0
    cmp r0, #0
    beq mb_n
    cmp r1, #16
    movgt r1, #16
    cmn r1, #16
    mvnlt r1, #15
    bl mb_put
mb_n:
    add r4, r4, #4
    add r5, r5, #0x1000
    subs r7, r7, #1
    bne mb_l
    pop {r4, r5, r6, r7, pc}
mb_back:
    push {r4, r5, r7, lr}
    ldr r4, =MV_MB
    ldr r5, =0x0400006C
    mov r7, #2
mk_l:
    bl mb_get
    ldr r1, [r4, #8]
    str r1, [r4]
    cmp r0, r1
    blne mb_put
    add r4, r4, #4
    add r5, r5, #0x1000
    subs r7, r7, #1
    bne mk_l
    pop {r4, r5, r7, pc}
@ r5 = register: r0 = level, negative for black
mb_get:
    ldrh r1, [r5]
    and r0, r1, #31
    tst r1, #0x8000
    rsbne r0, r0, #0
    bx lr
mb_put:
    cmp r1, #0
    moveq r2, #0
    movgt r2, #0x4000
    orrgt r2, r2, r1
    rsblt r2, r1, #0
    orrlt r2, r2, #0x8000
    strh r2, [r5]
    bx lr

@ ---- before A: work out the halves ----
m_calc:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #28
    mov r7, #0
mc_l:
    mov r0, r7
    bl bg_work
    cmp r5, #0
    beq mc_oam
    mov r0, sp
    bl bg_get
    ldrb r11, [r5, #0x14]
    ldr r8, =BGT
    add r8, r8, r7, lsl #6
    ldr r9, =BGH
    add r9, r9, r7, lsl #5
    mov r10, #0
    mov r6, #0
mc_v:
    ldr r0, [sp, r6, lsl #2]
    ldr r1, [r8, r6, lsl #2]
    str r0, [r8, r6, lsl #2]
    add r3, r8, #28
    sub r2, r0, r1
    cmp r6, #2
    bgt mc_big
    beq mc_ang
@ place: a layer without rotation wraps at 512. Whole pixels: up, so that on screen it rounds as the sprites do
    cmp r11, #0
    moveq r2, r2, lsl #23
    moveq r2, r2, asr #23
    ldr r12, [r3, r6, lsl #2]
    str r2, [r3, r6, lsl #2]
    push {r0, r1, r2}
    mov r0, r2
    mov r1, r12
    bl moving
    mov r3, r0
    pop {r0, r1, r2}
    cmp r3, #0
    movne r3, #1
    addne r2, r2, #1
    moveq r2, #0
    b mc_put
mc_ang:
    mov r2, r2, lsl #16
    mov r2, r2, asr #16
    mov r3, #0x2000
    b mc_lim
mc_big:
    cmp r6, #5
    movlt r3, #0x1000
    movge r3, #32
mc_lim:
    cmp r2, r3
    movgt r2, #0
    cmn r2, r3
    movlt r2, #0
@ r1 = value on screen, r2 = change
mc_put:
    add r1, r1, r2, asr #1
    movs r2, r2, asr #1
    movne r10, #1
    str r1, [r9, r6, lsl #2]
    add r6, r6, #1
    cmp r6, #7
    blt mc_v
    str r10, [r8, #56]
    add r7, r7, #1
    cmp r7, #8
    blt mc_l
mc_oam:
    ldr r0, =MV
    mov r1, #0
    str r1, [r0, #M_CHG]
    mov r1, #1
    str r1, [r0, #M_READY]
    bl oam_calc
    add sp, sp, #28
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ r0 = change now, r1 = the change before: r0 = 1 if it is a movement and not a jump
moving:
    rsbs r2, r0, #0
    movmi r2, r0
    cmp r2, #NEAR
    movle r0, #1
    bxle lr
    teq r0, r1
    movmi r0, #0
    bxmi lr
    rsbs r3, r1, #0
    movmi r3, r1
    cmp r2, r3, lsl #2
    movle r0, #1
    movgt r0, #0
    bx lr

@ ---- sprites ----
@ r4 = on screen (SAV), r5 = the game's copy, r6 = how it was sent last (PS), r7 = OUT, r8 = DLT, r9 = DLN,
@ r10 = sprite, r11 = where its pair was, less r10
oam_calc:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r12, =SAV
    mov lr, #0x07000000
    mov r11, #64
oc_c:
    ldmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    subs r11, r11, #1
    bne oc_c
    ldr r12, =SAV
    ldr lr, =OUT
    mov r11, #64
oc_d:
    ldmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    subs r11, r11, #1
    bne oc_d
    ldr r9, =DLN
    mov r0, #0
    mov r1, #256
oc_z:
    str r0, [r9], #4
    subs r1, r1, #1
    bne oc_z
    ldr r4, =SAV
    ldr r5, =OAM_SHADOW
    ldr r6, =PS
    ldr r7, =OUT
    ldr r8, =DLT
    ldr r9, =DLN
    bl oam_one
    add r4, r4, #0x400
    add r5, r5, #OAM_SHADOW_B
    add r6, r6, #0x400
    add r7, r7, #0x400
    add r8, r8, #0x200
    add r9, r9, #0x200
    bl oam_one
@ what is about to be sent, and the changes
    ldr r12, =PS
    ldr lr, =OAM_SHADOW
    mov r11, #64
oc_e:
    ldmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    cmp r11, #33
    addeq lr, lr, #OAM_SHADOW_B-0x400
    subs r11, r11, #1
    bne oc_e
    ldr r12, =DLT
    ldr lr, =DLN
    mov r11, #32
oc_f:
    ldmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    subs r11, r11, #1
    bne oc_f
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

oam_one:
    push {r8, r9, lr}
    sub sp, sp, #4
    mov r0, #0
    str r0, [sp]                @ rotation groups already done
    mov r10, #0
    mov r11, #0
oo_l:
    ldr r0, [r4, r10, lsl #3]
    ldr r1, [r6, r10, lsl #3]
    cmp r0, r1
    bne oo_n                    @ on screen there is something else than what the game sent: leave it
    and r2, r0, #0x300
    cmp r2, #0x200
    beq oo_n                    @ hidden
    add r2, r4, r10, lsl #3
    ldrh r2, [r2, #4]
    add r3, r6, r10, lsl #3
    ldrh r3, [r3, #4]
    cmp r2, r3
    bne oo_n
@ its pair: first where the last one was
    bl oo_mask
    add r3, r10, r11
    cmp r3, #128
    bhs oo_scan
    bl oo_same
    beq oo_pair
oo_scan:
    bl oo_search
    cmp r3, #0
    bge oo_found
@ the same sprite with another drawing
    mov r3, r10
    ldr r1, [r5, r3, lsl #3]
    eor r1, r1, r0
    tst r1, r12
    bne oo_n
    add r1, r5, r3, lsl #3
    ldrh r1, [r1, #4]
    eor r1, r1, r2
    tst r1, #0xFC00
    bne oo_n
    b oo_pair
oo_found:
    sub r11, r3, r10
@ r0 = attributes 0 and 1 on screen, r3 = its pair
oo_pair:
    ldr r1, [r5, r3, lsl #3]
    push {r0, r1, r3}
    sub r2, r1, r0
    mov r2, r2, lsl #24
    mov r2, r2, asr #24         @ dy
    mov r1, r1, lsr #16
    sub r1, r1, r0, lsr #16
    mov r1, r1, lsl #23
    mov r1, r1, asr #23         @ dx
    orrs r12, r1, r2
    beq oo_still
    mov r12, r2, lsl #16
    mov r12, r12, lsr #16
    orr r12, r12, r1, lsl #16
    str r12, [r9, r3, lsl #2]
    ldr r12, [r8, r10, lsl #2]  @ its change in the last turn
    push {r1, r2}
    mov r0, r1
    mov r1, r12, asr #16
    bl moving
    cmp r0, #0
    ldrne r0, [sp, #4]
    movne r1, r12, lsl #16
    movne r1, r1, asr #16
    blne moving
    pop {r1, r2}
    cmp r0, #0
    beq oo_still
    ldr r0, [sp]
    add r3, r0, r2, asr #1
    and r3, r3, #0xFF
    bic r12, r0, #0xFF
    orr r12, r12, r3
    mov r3, r0, lsr #16
    add r3, r3, r1, asr #1
    mov r3, r3, lsl #23
    bic r12, r12, #0x1000000
    bic r12, r12, #0xFF0000
    orr r12, r12, r3, lsr #7
    cmp r12, r0
    beq oo_still
    str r12, [r7, r10, lsl #3]
    ldr r3, =MV
    str r3, [r3, #M_CHG]
oo_still:
    pop {r0, r1, r3}
    tst r0, #0x100
    beq oo_n
@ rotation and size: the four numbers of its group, once per group
    mov r0, r0, lsr #25
    and r0, r0, #31
    mov r1, r1, lsr #25
    and r1, r1, #31
    ldr r2, [sp]
    mov r3, #1
    tst r2, r3, lsl r0
    bne oo_n
    orr r2, r2, r3, lsl r0
    str r2, [sp]
    bl oam_rot
oo_n:
    add r10, r10, #1
    cmp r10, #128
    blt oo_l
    add sp, sp, #4
    pop {r8, r9, pc}

@ r12 = bits of attributes 0 and 1 that must be the same (the rotation group may change)
oo_mask:
    ldr r12, =0xFE00FF00
    tst r0, #0x100
    bicne r12, r12, #0x3E000000
    bx lr

@ r0, r2 = sprite, r3 = candidate: equal if it is the same drawing
oo_same:
    ldr r1, [r5, r3, lsl #3]
    eor r1, r1, r0
    tst r1, r12
    bxne lr
    add r1, r5, r3, lsl #3
    ldrh r1, [r1, #4]
    cmp r1, r2
    bx lr

@ the nearest with the same drawing, at most 24 pixels away: r3 = which, -1 = none
oo_search:
    push {r4, r6, r7, r8, r9, lr}
    mvn r7, #0
    mov r8, #49
    mov r3, #0
os_l:
    bl oo_same
    bne os_n
    ldr r1, [r5, r3, lsl #3]
    sub r4, r1, r0
    mov r4, r4, lsl #24
    movs r4, r4, asr #24
    rsbmi r4, r4, #0
    mov r1, r1, lsr #16
    sub r1, r1, r0, lsr #16
    mov r1, r1, lsl #23
    movs r1, r1, asr #23
    rsbmi r1, r1, #0
    cmp r1, #24
    cmple r4, #24
    bgt os_n
    add r1, r1, r4
    cmp r1, r8
    movlt r8, r1
    movlt r7, r3
os_n:
    add r3, r3, #1
    cmp r3, #128
    blt os_l
    mov r3, r7
    pop {r4, r6, r7, r8, r9, pc}

@ r0 = group on screen, r1 = group in the game's copy
oam_rot:
    push {r8, r9, r10, r11, lr}
    add r0, r0, r0
    mov r0, r0, lsl #4
    add r0, r0, #6
    mov r1, r1, lsl #5
    add r1, r1, #6
    add r8, r4, r0
    add r9, r5, r1
    add r10, r7, r0
    mov r11, #4
or_t:
    ldrsh r2, [r8], #8
    ldrsh r3, [r9], #8
    subs r3, r3, r2
    rsbmi r12, r3, #0
    movpl r12, r3
    cmp r12, #0x100
    popgt {r8, r9, r10, r11, pc}
    subs r11, r11, #1
    bne or_t
    sub r8, r8, #32
    sub r9, r9, #32
    mov r11, #4
or_l:
    ldrsh r2, [r8], #8
    ldrsh r3, [r9], #8
    subs r3, r3, r2
    ldrne r12, =MV
    strne r12, [r12, #M_CHG]
    add r2, r2, r3, asr #1
    strh r2, [r10], #8
    subs r11, r11, #1
    bne or_l
    pop {r8, r9, r10, r11, pc}

@ ---- the library's setter: r0, r1 = x, y (already in its work), r6 = layer ----
.if !BGSET_THUMB
m_set:
    ldr r3, =MV
    ldr r12, [r3, #M_MODE]
    ldr r3, [r3, #M_TASKS]
    cmp r12, #0
    cmpne r3, #1
    beq ms_now
    ldr r3, =MV
    ldr r12, [r3, #M_PEND]
    mov r2, #1
    orr r12, r12, r2, lsl r6
    str r12, [r3, #M_PEND]
    pop {r3, r4, r5, r6, r7, pc}
@ r0 = layer: write its registers from the work, with the library's own code
bg_hw:
    push {r3, r4, r5, r6, r7, lr}
    mov r6, r0
    ldr r7, =BGW
    ldr r2, [r7]
    mov r5, #0x2C
    mul r5, r6, r5
    add r1, r2, r5
    ldr r0, [r1, #0x14]
    ldr r1, [r1, #0x18]
    ldr r4, =0x1FF
ms_now:
    ldr r2, [r7]
    ldr r12, =BGSET_CASES
    cmp r6, #7
    addls pc, r12, r6, lsl #2
    pop {r3, r4, r5, r6, r7, pc}
.endif
    .ltorg
