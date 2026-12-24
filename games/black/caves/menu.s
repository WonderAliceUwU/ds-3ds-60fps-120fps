@ Menus, dialogs, title and the 2D layers of every scene at 120 pictures a second (ARM, at 0x023CC000). Optional
@ add-on to the 120 fps overworld codes of Black and White 2.
@ Nothing of the logic is touched: the main loop still turns 60 times a second and at 120 Hz a turn lasts two VBlanks,
@ A and B. The game's own VBlank work (OAM, scroll registers, tiles, palettes, fades) runs after B, as in the
@ original. At A this cave shows the 2D sprites and the scroll, rotation and size of the layers half way between the
@ picture on screen and the one that B will bring. Then it all goes back to what the game expects.
@ In the field the 2D also steps every other turn (30 times a second), so there it goes by quarters, as the field's own
@ 3D does (field.s): 1/4 at A, 2/4 after the VBlank work, 3/4 at the next A, and the step itself at the next B.
@ Entry points:
@  m_loop   main loop's wait, in the turns where neither the field nor a battle drew
@  m_swap   main loop's 3D buffer swap: in those same turns it goes after A, so the 3D picture appears at B with the 2D
@  m_tasks  main loop's call to that VBlank work
@  m_vbl    the game's VBlank interrupt: counts them
@  m_aff    end of the SDK's function that writes the rotation and size of a layer
@  m_set    middle of the library's function that sets a layer's place: at 120 Hz the register waits for A and B
@  M_TOP, M_MID, M_END (first words of the cave): called by the waits of field.s and battle.s in their turns
.equ MV,       0x023CE000   @ variables, zero until used
.equ M_MODE,   0x00         @ 1 = running at 120 Hz
.equ M_DEFER,  0x04         @ a 3D swap is waiting for A
.equ M_READY,  0x0C         @ 1 = the list and the layers' values for A belong to this turn, 2 = shown
.equ M_PEND,   0x10         @ layers whose register write was put off, one bit each
.equ M_A,      0x14         @ counters for the tests: turns, pictures at A
.equ M_TURNS,  0x18
.equ M_V,      0x1C         @ VBlanks (m_vbl)
.equ M_T0,     0x20         @ M_V at the end of the last turn
.equ M_TASKS,  0x24         @ 1 = inside the game's VBlank work
.equ M_MB,     0x28         @ main and sub brightness, last turn (value), and the ones to put back (+8)
.equ MV_MB,    0x023CE028
.equ M_KIND,   0x08         @ this turn: 0 = the scene steps in every turn, 1 = the field's step, 2 = the turn after it
.equ M_FA,     0x38         @ layers to show at A, one bit each
.equ M_FT,     0x3C         @ and after the VBlank work (2/4)
.equ M_FQ,     0x40         @ and at A of the next turn (3/4)
.equ M_D60,    0x44         @ what moved in the last turn of kind 2: layers, and sprites of each screen (bits 8, 9)
.equ M_TITLE,  0x48         @ the title's work, when it owes its whole picture (it has drawn the half-way one)
.equ M_TRAIL,  0x4C         @ 1 = the title drew twice in this turn
.equ M_AFSET,  0x50         @ who writes the place of a layer: 1 = the setter of the library (at B), 2 = this cave (half way)
.equ M_LATE,   0x54         @ layers whose place was set inside the VBlank work, one bit each
.equ M_LATEW,  0x58         @ and the ones that it left half way: whole at A
.equ M_AFU,    0x5C         @ layers whose new rotation and size wait in the library's work, one bit each
.equ M_ZOOM,   0x60         @ not 0 = a layer turns or changes its size in this turn
.equ ZOOM_MAX, 24           @ pixels: then many sprites with the same drawing go over it, and a longer way is another sprite
.equ AFF,      0x023CF000   @ 4 layers x 64 (main 2, 3, sub 2, 3): rotation and size
.equ AF_FLAG,  16           @ +0 the values the game wants (4 registers), +16 flags
.equ AF_SETV,  32           @ what the setter wrote
.equ AF_OLD,   48           @ the values before this turn's
.equ AF_D,     1            @ half way on screen: the whole goes at the next A
.equ AF_S,     2            @ written outside of the VBlank work: it counts if nothing else comes in it
.equ AF_P,     4            @ and it was the library's setter
.equ AF_M,     16           @ A already showed the way to the values of this turn
.equ AF_L,     8            @ the last one was the library's setter: a plain place, that bg_some can show half way
.equ CAML,     0x023CEFC0   @ the title's last whole camera (9 words), where the track moves by itself (T_SEP)
.equ BGT,      0x023CE100   @ 8 layers x 64: 7 values of the last turn, 7 last changes
.equ BGD,      0x023CE300   @ 8 layers x 8: change of x, y in this turn
.equ PS,       0x023CE400   @ the game's copy of the OAM as it was sent last (2 x 0x400)
.equ BGA,      0x023CEC00   @ 8 layers x 32: 7 values for A
.equ BG2,      0x023CED00   @ the same for 2/4
.equ BG3,      0x023CEE00   @ and 3/4
.equ SAV,      0x023CF400   @ OAM on screen now
.equ DLT,      0x023CFC00   @ last change of each sprite of the game's copy: 256 words, y | x << 16
.equ DLN,      0x023CDC00   @ the same, being written
@ lists of OAM words to write: how many (at -4), then address, value, value to put back
.equ LA,       0x023C4010   @ at A
.equ L2,       0x023C6010   @ 2/4, after the VBlank work
.equ L3,       0x023C8010   @ 3/4, at A of the next turn
.equ L_MAX,    600
.equ FIELD_RAN, 0x023DFC70
.equ BATTLE_DREW, 0x023DA000
.equ NEAR,     8            @ pixels: a smaller change of a sprite always goes half way, a bigger one only if it was moving
@ already or if it goes with a layer
.equ BGNEAR,   64           @ the same for a layer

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
    push {r0, r1}
    bl anim_patch
    bl t_patch
    pop {r0, r1}
    ldr r4, =MV
    ldr r5, =0x04FFFA80
    ldr r2, [r5]
    cmp r2, #2
    beq ml_on
    push {r0, r1}
    mov r0, #0
    str r0, [r4, #M_MODE]
    bl t_second
    mov r0, #0
    str r0, [r4, #M_READY]
    bl m_end
    bl m_flush
    pop {r0, r1}
    pop {r4, r5, r6, lr}
    ldr pc, =OS_WAITIRQ
ml_on:
    str r2, [r5]
    ldr r6, [r4, #M_MODE]
    mov r0, #0
    str r0, [r4, #M_KIND]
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
    mov r0, #1
    bl t_second
ml_b:
    mov r0, #0
    bl t_second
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
    bl af_settle
    bl bg_late
    ldr r0, [r4, #M_TRAIL]
    cmp r0, #0
    blne t_trail
    mov r0, #0
    str r0, [r4, #M_TRAIL]
@ 2/4 of the field's step
    ldr r0, [r4, #M_FT]
    cmp r0, #0
    ldrne r1, =BG2
    blne bg_some
    ldr r0, =L2
    bl oam_put
    mov r0, #0
    str r0, [r4, #M_FT]
    ldr r1, =L2-4
    str r0, [r1]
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
    ldr r12, [r0, #M_TITLE]
    orr r2, r2, r12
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
    bne mt_off
    ldr r0, =FIELD_RAN
    ldr r1, [r0]
    cmp r1, #0
    ldrne r1, [r0, #8]          @ 2 in the turn of the step, 4 in the next one
    mov r1, r1, lsr #1
    str r1, [r4, #M_KIND]
    bl m_calc
mt_off:
    pop {r0, r1, r4, lr}
    bx lr

@ ---- A: everything half way ----
m_mid:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r4, =MV
    bl af_whole
    ldr r0, [r4, #M_LATEW]
    mov r1, #0
    str r1, [r4, #M_LATEW]
    bl bg_some
    ldr r0, [r4, #M_READY]
    cmp r0, #1
    bne mm_end
    mov r0, #2
    str r0, [r4, #M_READY]
    ldr r0, [r4, #M_A]
    add r0, r0, #1
    str r0, [r4, #M_A]
    ldr r0, =LA
    bl oam_put
    ldr r0, [r4, #M_FA]
    ldr r1, =BGA
    bl bg_some
    bl mb_mid
mm_end:
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ ---- B: back to what the game expects, before its own VBlank work ----
m_end:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r4, =MV
    ldr r0, [r4, #M_V]
    str r0, [r4, #M_T0]
    bl af_whole
    ldr r5, [r4, #M_READY]
    mov r0, #0
    str r0, [r4, #M_READY]
    cmp r5, #2
    bne me_bg
    ldr r0, =LA
    bl oam_back
    bl mb_back
me_bg:
    ldr r0, [r4, #M_PEND]
    ldr r2, [r4, #M_LATEW]
    orr r0, r0, r2
    mov r1, #0
    str r1, [r4, #M_PEND]
    str r1, [r4, #M_LATEW]
    cmp r5, #2
    ldreq r1, [r4, #M_FA]
    ldreq r2, [r4, #M_AFU]
    biceq r1, r1, r2
    orreq r0, r0, r1
    mov r1, #0
    bl bg_some
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ r0 = list: write its values, or (oam_back) the ones to put back
oam_put:
    mov r12, #4
    b op_go
oam_back:
    mov r12, #8
op_go:
    push {r4, lr}
    ldr r1, [r0, #-4]
op_l:
    subs r1, r1, #1
    popmi {r4, pc}
    ldr r2, [r0]
    ldr r3, [r0, r12]
    str r3, [r2]
    add r0, r0, #12
    b op_l

@ ---- layers ----
@ values of a layer in the library's work, from its entry: x, y, angle, scale x, y, centre x, y
@ r0 = layers, one bit each, r1 = table with their values (32 bytes each), 0 = the work's own
bg_some:
    push {r4, r5, r6, r7, r8, lr}
    sub sp, sp, #32
    mov r7, r0
    mov r8, r1
    mov r4, #0
bp_l:
    mov r0, #1
    tst r7, r0, lsl r4
    beq bp_n
    mov r0, r4
    bl bg_work
    cmp r5, #0
    beq bp_n
    cmp r8, #0
    beq bp_own
    mov r0, sp
    bl bg_get
    add r0, r8, r4, lsl #5
    bl bg_store
    ldr r0, =MV
    ldr r0, [r0, #M_AFU]
    mov r1, #1
    tst r0, r1, lsl r4
    mov r0, r4
    mov r1, #2
    bleq bg_hws
    blne af_upd
    mov r0, sp
    bl bg_store
    b bp_n
bp_own:
    mov r0, r4
    mov r1, #1
    bl bg_hws
bp_n:
    add r4, r4, #1
    cmp r4, #8
    blt bp_l
    add sp, sp, #32
    pop {r4, r5, r6, r7, r8, pc}

@ after the VBlank work: layers that it moved itself, too late for A. Half way now, whole at the next A
bg_late:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #64             @ the values to show, +32: the game's
    ldr r4, =MV
    ldr r9, [r4, #M_LATE]
    mov r0, #0
    str r0, [r4, #M_LATE]
    ldr r0, [r4, #M_MODE]
    cmp r0, #0
    moveq r9, #0
    mov r7, #0
bt_l:
    mov r0, #1
    tst r9, r0, lsl r7
    beq bt_n
    mov r0, r7
    bl bg_work
    cmp r5, #0
    beq bt_n
    ldrb r0, [r5, #0x14]
    cmp r0, #0
    bne bt_n
    mov r0, sp
    bl bg_get
    add r0, sp, #32
    bl bg_get
    ldr r8, =BGT
    add r8, r8, r7, lsl #6
    mov r10, #0                 @ not 0 = something half way
    mov r6, #0
bt_v:
    ldr r0, [sp, r6, lsl #2]
    ldr r11, [r8, r6, lsl #2]
    str r0, [r8, r6, lsl #2]
    sub r0, r0, r11
    mov r0, r0, lsl #23
    movs r0, r0, asr #23
    beq bt_w
    rsbs r1, r0, #0
    movmi r1, r0
    cmp r1, #BGNEAR/2
    bgt bt_w
    add r0, r0, #1
    add r0, r11, r0, asr #1
    str r0, [sp, r6, lsl #2]
    mov r10, #1
bt_w:
    add r6, r6, #1
    cmp r6, #2
    blt bt_v
    cmp r10, #0
    beq bt_n
    mov r0, sp
    bl bg_store
    mov r0, r7
    mov r1, #2
    bl bg_hws
    add r0, sp, #32
    bl bg_store
    ldr r0, [r4, #M_LATEW]
    mov r1, #1
    orr r0, r0, r1, lsl r7
    str r0, [r4, #M_LATEW]
bt_n:
    add r7, r7, #1
    cmp r7, #8
    blt bt_l
    add sp, sp, #64
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ r0 = layer: the library's own update of a layer with rotation and size, from the values in its work now
af_upd:
    push {r4, r5, r6, lr}
    ldr r4, =MV
    mov r1, #2
    str r1, [r4, #M_AFSET]
    ldr r5, =BGW
    ldr r5, [r5]
    ldrh r6, [r5, #4]           @ the layers that wait
    mov r1, #1
    mov r1, r1, lsl r0
    strh r1, [r5, #4]
    and r1, r0, #1
    and r2, r0, #4
    ldr r3, =AFF
    add r3, r3, r1, lsl #6
    add r3, r3, r2, lsl #5
    ldr r1, [r3, #AF_FLAG]
    orr r1, r1, #AF_M
    str r1, [r3, #AF_FLAG]
    ldr r12, =BGUPD
    mov lr, pc
    bx r12
    strh r6, [r5, #4]
    mov r0, #0
    str r0, [r4, #M_AFSET]
    pop {r4, r5, r6, pc}

bg_hws:
    push {r4, lr}
    ldr r4, =MV
    str r1, [r4, #M_AFSET]
    bl bg_hw
    mov r0, #0
    str r0, [r4, #M_AFSET]
    pop {r4, pc}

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

    .ltorg
@ ---- layers with rotation and size ----
@ Their registers are worked out in the VBlank work itself (by the library or by the scene), too late for A. So the new
@ values go half way there and whole at the next A: the same even steps, half a turn later. A jump goes whole at once.
@ End of the SDK's function: r0 = registers, r5 = first one, r1, r4 = halves of the second, r2, r3 = x, y (<< 4)
m_aff:
    orr r1, r4, r1, lsr #16
    mov r4, r5
    mov r5, r1
    mov r6, r2, asr #4
    mov r7, r3, asr #4
    bic r12, r0, #0x1000
    bic r12, r12, #0x10
    ldr r1, =0x04000020
    cmp r12, r1
    bne ma_out
    ldr r8, =AFF
    and r1, r0, #0x10
    add r8, r8, r1, lsl #2
    tst r0, #0x1000
    addne r8, r8, #0x80
    ldr r12, =MV
    ldr r1, [r12, #M_MODE]
    cmp r1, #0
    bne ma_on
    stmia r8, {r4, r5, r6, r7}
    str r1, [r8, #AF_FLAG]
ma_out:
    stmia r0, {r4, r5, r6, r7}
    pop {r4, r5, r6, r7, r8, pc}
ma_on:
    ldr r2, [r12, #M_AFSET]
    cmp r2, #2
    beq ma_out
    ldr r1, [r12, #M_TASKS]
    cmp r1, #0
    bne ma_task
    ldr r1, [r8, #AF_FLAG]
    bic r1, r1, #AF_P
    orr r1, r1, #AF_S
    cmp r2, #1
    orreq r1, r1, #AF_P
    str r1, [r8, #AF_FLAG]
    add r8, r8, #AF_SETV
    stmia r8, {r4, r5, r6, r7}
    b ma_out
ma_task:
    push {r9, r10, r11}
    ldr r1, [r8, #AF_FLAG]
    tst r1, #AF_M
    beq ma_new
    stmia r8, {r4, r5, r6, r7}
    pop {r9, r10, r11}
    b ma_out
ma_new:
    tst r1, #AF_D
    bne ma_old                  @ again in the same turn: still from the values before it
    ldmia r8, {r2, r3, r9, r10}
    add r12, r8, #AF_OLD
    stmia r12, {r2, r3, r9, r10}
ma_old:
    stmia r8, {r4, r5, r6, r7}
    mov r1, #0
    str r1, [r8, #AF_FLAG]
    add r12, r8, #AF_OLD
    ldmia r12, {r9, r10, r11, r12}
    bl af_half
    cmp r1, #0
    movne r1, #AF_D
    str r1, [r8, #AF_FLAG]
    stmia r0, {r4, r5, r6, r7}
    pop {r9, r10, r11}
    pop {r4, r5, r6, r7, r8, pc}

@ r4-r7 = new values, r9-r12 = old ones: r4-r7 = half way and r1 = 1, or nothing changed and r1 = 0 (a jump, or equal)
@ Keeps r0, r8
af_half:
    push {r0, r8, lr}
    teq r4, r9
    teqeq r5, r10
    teqeq r6, r11
    teqeq r7, r12
    moveq r1, #0
    popeq {r0, r8, pc}
@ r0 = change of the texture at the middle of the screen (128, 96), 1/256 of a pixel
    mov r0, r4
    mov r1, r9
    sub r2, r6, r11
    bl af_axis
    cmp r1, #0
    popeq {r0, r8, pc}
    mov lr, r3                  @ the first register, half way
    push {lr}
    mov r0, r5
    mov r1, r10
    sub r2, r7, r12
    bl af_axis
    pop {lr}
    cmp r1, #0
    popeq {r0, r8, pc}
    mov r4, lr
    mov r5, r3
    add r6, r6, r11
    mov r6, r6, asr #1
    add r7, r7, r12
    mov r7, r7, asr #1
    pop {r0, r8, pc}

@ r0, r1 = a register with two of the numbers, new and old, r2 = change of its place: r1 = 0 if it is a jump, r3 = half way
af_axis:
    push {r4, r5, r6, r7, lr}
    mov r4, r0, lsl #16
    mov r4, r4, asr #16
    mov r5, r1, lsl #16
    mov r5, r5, asr #16
    mov r6, r0, asr #16
    mov r7, r1, asr #16
    add r3, r4, r5
    add lr, r6, r7
    mov r3, r3, lsl #15         @ (sum / 2) in the low half
    mov r3, r3, lsr #16
    mov lr, lr, asr #1
    orr r3, r3, lr, lsl #16
    sub r4, r4, r5
    sub r6, r6, r7
    add r2, r2, r4, lsl #7
    add r2, r2, r6, lsl #6
    add r2, r2, r6, lsl #5
    mov r1, #1
    cmp r4, #0x80
    movgt r1, #0
    cmn r4, #0x80
    movlt r1, #0
    cmp r6, #0x80
    movgt r1, #0
    cmn r6, #0x80
    movlt r1, #0
    cmp r2, #0x2000
    movgt r1, #0
    cmn r2, #0x2000
    movlt r1, #0
    pop {r4, r5, r6, r7, pc}

@ at A, or at B if there was no A: the ones half way on screen go whole
af_whole:
    push {r4, r5, r6, r7, lr}
    ldr r12, =AFF
    ldr r3, =0x04000020
    mov r2, #4
aw_l:
    ldr r1, [r12, #AF_FLAG]
    tst r1, #AF_D
    beq aw_n
    bic r1, r1, #AF_D
    str r1, [r12, #AF_FLAG]
    ldmia r12, {r4, r5, r6, r7}
    stmia r3, {r4, r5, r6, r7}
aw_n:
    add r12, r12, #64
    add r3, r3, #0x10
    cmp r2, #3
    addeq r3, r3, #0x1000
    subeq r3, r3, #0x20
    subs r2, r2, #1
    bne aw_l
    pop {r4, r5, r6, r7, pc}

@ after the VBlank work: what was written outside of it stays, if nothing came in it
af_settle:
    push {r4, r5, r6, r7, lr}
    ldr r12, =AFF
    mov r2, #4
as_l:
    ldr r1, [r12, #AF_FLAG]
    bic r1, r1, #AF_M
    str r1, [r12, #AF_FLAG]
    tst r1, #AF_S
    beq as_n
    tst r1, #AF_P
    mov r1, #0
    movne r1, #AF_L
    str r1, [r12, #AF_FLAG]
    add r3, r12, #AF_SETV
    ldmia r3, {r4, r5, r6, r7}
    stmia r12, {r4, r5, r6, r7}
as_n:
    add r12, r12, #64
    subs r2, r2, #1
    bne as_l
    pop {r4, r5, r6, r7, pc}
    .ltorg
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

@ ---- before A: work out what to show ----
m_calc:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    sub sp, sp, #32
    ldr r4, =MV
    mov r0, #1
    str r0, [r4, #M_READY]
    mov r0, #0
    str r0, [r4, #M_FA]
    str r0, [r4, #M_ZOOM]
    ldr r1, [r4, #M_KIND]
    cmp r1, #0
    streq r0, [r4, #M_D60]
    cmp r1, #2
    beq mc_go
@ quarters that were left without their next turn: the layer gets its own place at B
    ldr r1, [r4, #M_FQ]
    ldr r2, [r4, #M_PEND]
    orr r2, r2, r1
    str r2, [r4, #M_PEND]
    str r0, [r4, #M_FQ]
mc_go:
    mov r7, #0
mc_l:
    mov r0, r7
    bl bg_work
    cmp r5, #0
    beq mc_oam
    bl layer
    add r7, r7, #1
    cmp r7, #8
    blt mc_l
mc_oam:
    bl oam_calc
    add sp, sp, #32
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ r7 = layer, r5 = its entry, r4 = MV
layer:
    push {r7, lr}
    sub sp, sp, #40             @ 28: the values now, +28: changed, +32: weight of A in quarters, +36: something to show
    mov r0, sp
    bl bg_get
    ldrb r11, [r5, #0x14]
    ldr r8, =BGT
    add r8, r8, r7, lsl #6
    mov r0, #0
    str r0, [sp, #28]
    str r0, [sp, #36]
    mov r9, #1
    mov r9, r9, lsl r7          @ its bit
    ldr r1, [r4, #M_KIND]
    mov r0, #2
    cmp r1, #1
    bne la_w
    ldr r2, [r4, #M_D60]
    tst r2, r9
    moveq r0, #1
la_w:
    str r0, [sp, #32]
    mov r6, #0
la_v:
    ldr r0, [sp, r6, lsl #2]
    ldr r1, [r8, r6, lsl #2]    @ in the last turn
    str r0, [r8, r6, lsl #2]
    subs r2, r0, r1
    cmp r6, #2
    bgt la_big
    beq la_ang
@ place: a layer without rotation wraps at 512
    cmp r11, #0
    moveq r2, r2, lsl #23
    moveq r2, r2, asr #23
    ldr r3, =BGD
    add r3, r3, r7, lsl #3
    str r2, [r3, r6, lsl #2]
    add r3, r8, #28
    ldr r12, [r3, r6, lsl #2]
    ldr r10, [r4, #M_KIND]
    cmp r10, #2
    strne r2, [r3, r6, lsl #2]
    push {r0, r1, r2}
    mov r0, r2
    mov r1, r12
    mov r2, #BGNEAR
    bl moving
    cmp r0, #0
    pop {r0, r1, r2}
    ldr r3, [sp, #28]
    orr r3, r3, r2
    str r3, [sp, #28]
    moveq r2, #0
    movne r3, #3                @ whole pixels: up, so that on screen it rounds as the sprites do
    moveq r3, #0
    beq la_jump
    b la_put
la_ang:
    mov r2, r2, lsl #16
    mov r2, r2, asr #16
    mov r3, #0x2000
    b la_lim
la_big:
    cmp r6, #5
    movlt r3, #0x1000
    movge r3, #32
la_lim:
    ldr r12, [sp, #28]
    orr r12, r12, r2
    str r12, [sp, #28]
    cmp r2, #0
    cmpne r11, #0
    beq la_same
    ldr r12, =BGD
    add r12, r12, r7, lsl #3
    mov r10, #0
    str r10, [r12]
    str r10, [r12, #4]
    str r9, [r4, #M_ZOOM]
la_same:
    cmp r2, r3
    movgt r2, #0
    cmn r2, r3
    movlt r2, #0
    mov r3, #0
@ a jump: the old value until B, whole from there on
la_jump:
    cmp r2, #0
    movne r12, r1
    moveq r12, r0
    b la_put2
@ r0 = value now, r1 = before, r2 = change, r3 = rounding. BGA, BG2, BG3 are 0x100 bytes apart
la_put:
    mov r12, r1
la_put2:
    ldr r10, =BGA
    add r10, r10, r7, lsl #5
    add r10, r10, r6, lsl #2
    push {r12}
    ldr r12, [sp, #36]
    mul r12, r2, r12
    add r12, r12, r3
    add r12, r1, r12, asr #2
    str r12, [r10]
    cmp r12, r1
    ldrne r12, [sp, #40]
    orrne r12, r12, #1
    strne r12, [sp, #40]
    pop {r12}
    push {r1}
    add r1, r3, r2, lsl #1
    add r1, r12, r1, asr #2
    str r1, [r10, #0x100]
    cmp r1, r0
    ldrne r1, [sp, #40]
    orrne r1, r1, #2
    strne r1, [sp, #40]
    add r1, r2, r2, lsl #1
    add r1, r1, r3
    add r1, r12, r1, asr #2
    add r10, r10, #0x200
    ldr r12, [r4, #M_KIND]
    cmp r12, #2
    strne r1, [r10]             @ (in the turn after, BG3 still holds the 3/4 to show)
    pop {r1}
    add r6, r6, #1
    cmp r6, #7
    blt la_v
    ldr r0, [r4, #M_KIND]
    cmp r0, #2
    bne la_flags
@ the turn after a step: did it move here too?
    ldr r1, [sp, #28]
    ldr r2, [r4, #M_D60]
    cmp r1, #0
    biceq r2, r2, r9
    orrne r2, r2, r9
    str r2, [r4, #M_D60]
    ldr r1, [r4, #M_FQ]
    tst r1, r9
    beq la_flags
    bic r1, r1, r9
    str r1, [r4, #M_FQ]
    ldr r1, [r4, #M_FA]
    orr r1, r1, r9
    str r1, [r4, #M_FA]
    ldr r0, =BG3
    add r0, r0, r7, lsl #5
    sub r1, r0, #0x200
    ldmia r0, {r2, r3, r5, r6, r8, r10, r12}
    stmia r1, {r2, r3, r5, r6, r8, r10, r12}
    b la_end
la_flags:
    ldr r1, [sp, #36]
@ rotation and size have their own way (m_aff), and the library's setter would undo them
    cmp r11, #0
    beq la_plain
    and r2, r7, #1
    and r3, r7, #4
    ldr r0, =AFF
    add r0, r0, r2, lsl #6
    add r0, r0, r3, lsl #5
    ldr r0, [r0, #AF_FLAG]
    ldr r2, =BGW
    ldr r2, [r2]
    ldrh r2, [r2, #4]
    ldr r3, [r4, #M_AFU]
    bic r3, r3, r9
    tst r2, r9
    orrne r3, r3, r9
    str r3, [r4, #M_AFU]
    tsteq r0, #AF_L
    moveq r1, #0
la_plain:
    tst r1, #1
    ldrne r2, [r4, #M_FA]
    orrne r2, r2, r9
    strne r2, [r4, #M_FA]
    ldr r0, [sp, #32]
    cmp r0, #1
    bne la_end
    tst r1, #2
    beq la_end
    ldr r2, [r4, #M_FT]
    orr r2, r2, r9
    str r2, [r4, #M_FT]
    ldr r2, [r4, #M_FQ]
    orr r2, r2, r9
    str r2, [r4, #M_FQ]
la_end:
    add sp, sp, #40
    pop {r7, pc}

@ r0 = change now, r1 = the change before, r2 = always accepted up to here: r0 = 1 if it is a movement and not a jump
moving:
    push {r4, lr}
    rsbs r4, r0, #0
    movmi r4, r0
    cmp r4, r2
    movle r0, #1
    pople {r4, pc}
    teq r0, r1
    movmi r0, #0
    popmi {r4, pc}
    rsbs r3, r1, #0
    movmi r3, r1
    cmp r4, r3, lsl #2
    movle r0, #1
    movgt r0, #0
    pop {r4, pc}

    .ltorg
@ ---- sprites ----
@ r4 = on screen (SAV), r5 = the game's copy, r6 = how it was sent last (PS), r7 = 0 or 0x400 (screen),
@ r8 = DLT, r9 = DLN, r10 = sprite, r11 = where its pair was, less r10
oam_calc:
    push {r4, r5, r6, r7, r8, r9, r10, r11, lr}
    ldr r1, =MV
    ldr r0, [r1, #M_KIND]
    mov r2, #0
    ldr r12, =L2-4
    str r2, [r12]
    ldr r12, =LA-4
    str r2, [r12]
    ldr r12, =L3-4
    ldr r3, [r12]
    str r2, [r12]
    cmp r0, #2
    bne oc_all
    bl oc_d60
    cmp r3, #0
    beq oc_all
@ the turn after a step of the field: its 3/4
    ldr r0, =LA-4
    ldr r1, =L3
    str r3, [r0], #4
    add r3, r3, r3, lsl #1
oc_q:
    ldr r2, [r1], #4
    str r2, [r0], #4
    subs r3, r3, #1
    bne oc_q
    b oc_sent
oc_all:
    ldr r12, =SAV
    mov lr, #0x07000000
    mov r11, #64
oc_c:
    ldmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    subs r11, r11, #1
    bne oc_c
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
    mov r7, #0
    ldr r8, =DLT
    ldr r9, =DLN
    bl oam_one
    add r4, r4, #0x400
    add r5, r5, #OAM_SHADOW_B
    add r6, r6, #0x400
    mov r7, #0x400
    add r8, r8, #0x200
    add r9, r9, #0x200
    bl oam_one
    ldr r0, =MV
    ldr r0, [r0, #M_KIND]
    cmp r0, #2
    beq oc_sent
    ldr r12, =DLT
    ldr lr, =DLN
    mov r11, #32
oc_f:
    ldmia lr!, {r0, r1, r2, r3, r4, r5, r6, r7}
    stmia r12!, {r0, r1, r2, r3, r4, r5, r6, r7}
    subs r11, r11, #1
    bne oc_f
@ what is about to be sent
oc_sent:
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
    pop {r4, r5, r6, r7, r8, r9, r10, r11, pc}

@ did sprites move in the turn after a step? One bit per screen. Keeps r3
oc_d60:
    push {r3, lr}
    ldr r12, =MV
    ldr r0, [r12, #M_D60]
    bic r0, r0, #0x300
    ldr r1, =PS
    ldr r2, =OAM_SHADOW
    mov r4, #256
od_l:
    ldr r5, [r1], #8
    ldr r6, [r2], #8
    cmp r5, r6
    beq od_n
    cmp r4, #128
    orrgt r0, r0, #0x100
    orrle r0, r0, #0x200
od_n:
    cmp r4, #129
    addeq r2, r2, #OAM_SHADOW_B-0x400
    subs r4, r4, #1
    bne od_l
    str r0, [r12, #M_D60]
    pop {r3, pc}

.equ S_GRP,   0     @ rotation groups already done
.equ S_WA,    4     @ quarters of the way at A
.equ S_Q,     8     @ 1 = quarters (2/4 and 3/4 follow)
.equ S_LAY,   12    @ not 0 = a layer of this screen moves in this turn
.equ S_MAX,   16    @ searches left: a screen full of sprites without a pair must not eat the turn
.equ PAIRED,  0x023CEF00   @ bytes: sprites of the game's copy that have a pair on screen
oam_one:
@ are the sprites of this screen on?
    mov r0, #0x04000000
    add r0, r0, r7, lsl #2
    ldr r0, [r0]
    tst r0, #0x1000
    bxeq lr
    push {r8, r9, lr}
    sub sp, sp, #20
    mov r0, #40
    str r0, [sp, #S_MAX]
    ldr r0, =PAIRED
    mov r1, #0
    mov r2, #32
oo_z:
    str r1, [r0], #4
    subs r2, r2, #1
    bne oo_z
    ldr r0, =BGD
    add r0, r0, r7, lsr #5
    mov r2, #8
oo_y:
    ldr r3, [r0], #4
    orr r1, r1, r3
    subs r2, r2, #1
    bne oo_y
    str r1, [sp, #S_LAY]
    mov r0, #0
    str r0, [sp, #S_GRP]
    mov r1, #2
    ldr r3, =MV
    ldr r2, [r3, #M_KIND]
    cmp r2, #1
    bne oo_w
    ldr r2, [r3, #M_D60]
    cmp r7, #0
    moveq r3, #0x100
    movne r3, #0x200
    tst r2, r3
    moveq r1, #1
    moveq r0, #1
oo_w:
    str r1, [sp, #S_WA]
    str r0, [sp, #S_Q]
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
    ldr r12, =0xFE00FF00        @ what must be the same (the rotation group may change)
    tst r0, #0x100
    bicne r12, r12, #0x3E000000
    ldr r1, [sp, #S_LAY]
    cmp r1, #0
    beq oo_near
    ldr r1, [sp, #S_MAX]
    bl s_time
    bmi oo_near
    bl oo_lsearch
    cmp r3, #0
    bge oo_found
oo_near:
    add r3, r10, r11
    cmp r3, #128
    bhs oo_scan
    bl oo_same
    beq oo_pair
oo_scan:
    ldr r1, [sp, #S_MAX]
    bl s_time
    str r1, [sp, #S_MAX]
    mvnmi r3, #0
    blpl oo_search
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
    ldr r1, =PAIRED
    mov r2, #1
    strb r2, [r1, r3]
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
    ldr r12, =MV
    ldr r12, [r12, #M_ZOOM]
    cmp r12, #0
    beq oo_nozoom
    rsbs r12, r1, #0
    movmi r12, r1
    cmp r12, #ZOOM_MAX
    bgt oo_still
    rsbs r12, r2, #0
    movmi r12, r2
    cmp r12, #ZOOM_MAX
    ble oo_go
    b oo_still
oo_nozoom:
    ldr r12, [r8, r10, lsl #2]  @ its change in the last step
    push {r1, r2}
    mov r0, r1
    mov r1, r12, asr #16
    mov r2, #NEAR
    bl moving
    cmp r0, #0
    ldrne r0, [sp, #4]
    movne r1, r12, lsl #16
    movne r1, r1, asr #16
    movne r2, #NEAR
    blne moving
    cmp r0, #0
    pop {r1, r2}
    bne oo_go
    bl with_layer
    beq oo_go
@ (a jump: the old place until B)
    b oo_still
oo_go:
    ldr r0, [sp]
    ldr r3, [sp, #12+S_WA]
    mov r12, r0
    bl place
    ldr r3, [sp]
    add lr, r7, r10, lsl #3
    push {lr}
    ldr r12, =LA
    bl emit
    ldr r3, [sp, #12+S_Q]
    cmp r3, #0
    beq oo_still
    mov r3, #2
    ldr r0, [sp]
    ldr r12, [sp, #4]
    bl place
    ldr r3, [sp, #8]
    add lr, r7, r3, lsl #3
    push {lr}
    ldr r3, [sp, #8]
    ldr r12, =L2
    bl emit
    mov r3, #3
    ldr r0, [sp]
    ldr r12, [sp, #4]
    bl place
    ldr r3, [sp, #8]
    add lr, r7, r3, lsl #3
    push {lr}
    ldr r3, [sp, #8]
    ldr r12, =L3
    bl emit
oo_still:
    pop {r0, r1, r3}
    tst r0, #0x100
    beq oo_n
@ rotation and size: the four numbers of its group, once per group
    mov r0, r0, lsr #25
    and r0, r0, #31
    mov r1, r1, lsr #25
    and r1, r1, #31
    ldr r2, [sp, #S_GRP]
    mov r3, #1
    tst r2, r3, lsl r0
    bne oo_n
    orr r2, r2, r3, lsl r0
    str r2, [sp, #S_GRP]
    ldr r2, [sp, #S_WA]
    ldr r3, [sp, #S_Q]
    bl oam_rot
oo_n:
    add r10, r10, #1
    cmp r10, #128
    blt oo_l
    ldr r0, [sp, #S_LAY]
    ldr r1, [sp, #S_Q]
    cmp r0, #0
    cmpne r1, #0
    blne oam_new
    add sp, sp, #20
    pop {r8, r9, pc}

@ r1 = searches left: one less, and none when A is close (a search takes up to 8 lines at normal speed). N = none left
s_time:
    ldr r3, =0x04000006
    ldrh r3, [r3]
    sub r3, r3, #150
    cmp r3, #42
    movlo r1, #0
    subs r1, r1, #1
    bx lr

@ quarters: sprites that came in from outside the screen with the layer that moves
oam_new:
    push {r10, r11, lr}
    mov r10, #0
on_l:
    ldr r0, =PAIRED
    ldrb r0, [r0, r10]
    cmp r0, #0
    bne on_n
    ldr r0, [r5, r10, lsl #3]
    and r1, r0, #0x300
    cmp r1, #0x200
    beq on_n
    mov r1, r0, lsl #24
    mov r1, r1, lsr #24         @ y
    cmp r1, #192
    bge on_n
    ldr r3, =BGD
    add r3, r3, r7, lsr #5
    mov r11, #4
on_y:
    ldmia r3!, {r2, r12}
    orrs lr, r2, r12
    bne on_g
    subs r11, r11, #1
    bne on_y
    b on_n
on_g:
@ r2, r12 = the layer's change: where the sprite was = its place + that. Out of the screen?
    add r1, r1, r12
    cmp r1, #192
    bge on_go
    cmn r1, #32
    ble on_go
    mov r1, r0, lsr #16
    mov r1, r1, lsl #23
    mov r1, r1, asr #23
    add r1, r1, r2
    cmp r1, #256
    bge on_go
    cmn r1, #32
    bgt on_n
on_go:
    mov r11, r0
@ what is left of the way: 2 and 1 quarters back
    mov r1, r2
    mov r2, r12
    mov r12, r11
    mov r3, #2
    bl place
    mov r3, r11
    add lr, r7, r10, lsl #3
    push {lr}
    ldr r12, =L2
    bl emit
    mov r0, r11
    mov r12, r11
    mov r3, #1
    bl place
    mov r3, r11
    add lr, r7, r10, lsl #3
    push {lr}
    ldr r12, =L3
    bl emit
on_n:
    add r10, r10, #1
    cmp r10, #128
    blt on_l
    pop {r10, r11, pc}


@ r0 = attributes on screen, r1, r2 = dx, dy, r3 = quarters, r12 = attributes to use: r0 = those, in that place
@ (keeps r1, r2)
place:
    push {r4, r5, lr}
    mul r4, r2, r3
    add r4, r0, r4, asr #2
    and r4, r4, #0xFF
    mul r5, r1, r3
    mov lr, r0, lsr #16
    add r5, lr, r5, asr #2
    mov r5, r5, lsl #23
    bic r0, r12, #0xFF
    bic r0, r0, #0x1000000
    bic r0, r0, #0xFF0000
    orr r0, r0, r4
    orr r0, r0, r5, lsr #7
    pop {r4, r5, pc}

@ r12 = list, on the stack = offset in the OAM (emit drops it), r0 = value, r3 = value to put back. Keeps r1, r2
emit:
    cmp r0, r3
    addeq sp, sp, #4
    bxeq lr
    push {r1, r2, r4, lr}
    ldr r4, [sp, #16]
    add r4, r4, #0x07000000
    ldr r1, [r12, #-4]
    ldr r2, =L_MAX
    cmp r1, r2
    addlt r2, r1, #1
    strlt r2, [r12, #-4]
    addlt r1, r1, r1, lsl #1
    addlt r12, r12, r1, lsl #2
    strlt r4, [r12]
    strlt r0, [r12, #4]
    strlt r3, [r12, #8]
    pop {r1, r2, r4, lr}
    add sp, sp, #4
    bx lr

    .ltorg
@ Z = the sprite (r1, r2 = dx, dy) moves with a layer of its screen. (dy has 8 bits: 0x80 is either way)
with_layer:
    push {r1, r2, r4, r5, r6, lr}
    ldr r4, =BGD
    add r4, r4, r7, lsr #5
    mov r5, #4
wl_l:
    ldmia r4!, {r3, r6}
    adds r3, r3, r1
    addseq r6, r6, r2
    beq wl_end
    subs r5, r5, #1
    bne wl_l
    movs r5, #1
wl_end:
    pop {r1, r2, r4, r5, r6, pc}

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

@ the same drawing, moved as a layer of its screen did: r3 = which, -1 = none
oo_lsearch:
    push {r2, r8, r9, lr}
    add r3, r10, r11            @ first where the last pair was
    and r3, r3, #127
    mov r9, #128
ol_l:
    ldr r2, [sp]
    bl oo_same
    bne ol_n
    ldr r1, [r5, r3, lsl #3]
    sub r2, r1, r0
    mov r2, r2, lsl #24
    mov r2, r2, asr #24
    mov r1, r1, lsr #16
    sub r1, r1, r0, lsr #16
    mov r1, r1, lsl #23
    mov r1, r1, asr #23
    orrs r8, r1, r2
    beq ol_n
    mov r8, r3
    bl with_layer
    mov r3, r8
    popeq {r2, r8, r9, pc}
ol_n:
    add r3, r3, #1
    and r3, r3, #127
    subs r9, r9, #1
    bne ol_l
    mvn r3, #0
    ldr r1, [sp, #16+S_MAX]
    sub r1, r1, #1
    str r1, [sp, #16+S_MAX]
    pop {r2, r8, r9, pc}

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

@ r0 = group on screen, r1 = group in the game's copy, r2 = quarters at A, r3 = 1: 2/4 and 3/4 too
oam_rot:
    push {r2, r3, r6, r8, r9, r10, r11, lr}
    mov r10, r0, lsl #5
    add r10, r10, #4
    mov r6, r1, lsl #5
    add r6, r6, #4
    add r8, r4, r10
    add r9, r5, r6
    mov r11, #4
or_t:
    ldrsh r2, [r8, #2]
    ldrsh r3, [r9, #2]
    subs r3, r3, r2
    rsbmi r12, r3, #0
    movpl r12, r3
    cmp r12, #0x100
    popgt {r2, r3, r6, r8, r9, r10, r11, pc}
    add r8, r8, #8
    add r9, r9, #8
    subs r11, r11, #1
    bne or_t
    sub r8, r8, #32
    sub r9, r9, #32
    add r10, r10, r7
    add r6, r6, r7
    mov r11, #4
or_l:
    ldrsh r1, [r8, #2]
    ldrsh r2, [r9, #2]
    subs r2, r2, r1             @ r1 = number on screen, r2 = change
    beq or_n
    ldr r3, [sp]
    ldr r12, [r8]
    bl mix
    ldr r3, [r8]
    push {r10}
    ldr r12, =LA
    bl emit
    ldr r3, [sp, #4]
    cmp r3, #0
    beq or_n
    mov r3, #2
    ldr r12, [r9]
    bl mix
    ldr r3, [r9]
    ldr r12, =L2
    push {r6}
    bl emit
    mov r3, #3
    ldr r12, [r9]
    bl mix
    ldr r3, [r9]
    ldr r12, =L3
    push {r6}
    bl emit
or_n:
    add r8, r8, #8
    add r9, r9, #8
    add r10, r10, #8
    add r6, r6, #8
    subs r11, r11, #1
    bne or_l
    pop {r2, r3, r6, r8, r9, r10, r11, pc}
@ r0 = r12 with its upper half = r1 + r2 * r3 / 4
mix:
    push {r4, lr}
    mul r4, r2, r3
    add r4, r1, r4, asr #2
    mov r0, r12, lsl #16
    mov r0, r0, lsr #16
    orr r0, r0, r4, lsl #16
    pop {r4, pc}

@ ---- the title's 3D scene (its own function, TITLE_FN: camera on a track, three models with animations) ----
@ r0 = its work: +0 models, +4 which, +0xC camera track, +0x10 camera. In its turn it draws half a step back and
@ t_second, after A, the step itself. Joints and camera at half a frame: anim.s
t_draw:
    push {r4, r5, r6, lr}
    mov r4, r0
    ldr r5, =MV
    ldr r0, [r5, #M_MODE]
    cmp r0, #0
    bne td_half
    mov r0, #0x1000
    bl t_cam
    mov r0, #0
    bl t_block
    bl t_step
    pop {r4, r5, r6, pc}
td_half:
    str r4, [r5, #M_TITLE]
    mov r0, #0x800
    bl t_cam
    mov r0, #1
    bl t_block
    pop {r4, r5, r6, pc}

@ r0 = 1: there is time to draw
t_second:
    push {r4, r5, r6, lr}
    ldr r5, =MV
    ldr r4, [r5, #M_TITLE]
    cmp r4, #0
    popeq {r4, r5, r6, pc}
    mov r6, r0
    mov r0, #0
    str r0, [r5, #M_TITLE]
    str r6, [r5, #M_TRAIL]
    cmp r6, #0
    blne t_trail
    mov r0, #0x800
    bl t_cam
    cmp r6, #0
    movne r0, #0
    blne t_block
    bl t_step
    cmp r6, #0
    ldrne r12, =SWAP
    movne lr, pc
    bxne r12
    pop {r4, r5, r6, pc}

@ The title's screen is a capture of each picture mixed with the one before (12/16 new, 4/16 old), once per turn. Twice
@ per turn, the same trail is half and half
t_trail:
    ldr r1, =0x04000064
    ldr r0, [r1]
    ldr r2, =0x1F1F
    and r3, r0, r2
    ldr r12, =0x040C
    cmp r3, r12
    ldrne r12, =0x0808
    cmpne r3, r12
    bxne lr
    bic r0, r0, r2
    orr r0, r0, #0x0800
    orr r0, r0, #0x0008
    orr r0, r0, #0x80000000
    str r0, [r1]
    bx lr

@ the camera track r0 further
t_cam:
    push {r4, lr}
.if T_SEP
@ White 2 moves its track before the draw, so the first call (M_TITLE set) is half way from the last camera
    mov r12, r0
    ldr r0, [r4, #0x10]
    ldr r1, [r4, #0xC]
    push {r12}
    ldr r12, =T_TRACKCAM
    blx r12
    pop {r12}
    ldr r3, [r4, #0x10]
    add r3, r3, #0x20           @ position, up, target
    ldr r4, =CAML
    ldr r0, =MV
    ldr r0, [r0, #M_TITLE]
    cmp r0, #0
    moveq r12, #0x1000
    mov r2, #0
    cmp r12, #0x1000
    beq tc_save
tc_chk:
    ldr r0, [r3, r2]
    ldr r1, [r4, r2]
    subs r0, r0, r1
    rsbmi r0, r0, #0
    cmp r0, #0x1000             @ a cut: nothing half way
    popge {r4, pc}
    add r2, r2, #4
    cmp r2, #36
    blt tc_chk
    mov r2, #0
tc_mid:
    ldr r0, [r3, r2]
    ldr r1, [r4, r2]
    sub r1, r1, r0
    add r0, r0, r1, asr #1
    str r0, [r3, r2]
    add r2, r2, #4
    cmp r2, #36
    blt tc_mid
    pop {r4, pc}
tc_save:
    ldr r0, [r3, r2]
    str r0, [r4, r2]
    add r2, r2, #4
    cmp r2, #36
    blt tc_save
    pop {r4, pc}
.else
    mov r1, r0
    ldr r0, [r4, #0xC]
    ldr r12, =T_TRACK
    blx r12
    ldr r0, [r4, #0x10]
    ldr r1, [r4, #0xC]
    ldr r12, =T_TRACKCAM
    blx r12
    pop {r4, pc}
.endif

@ draws. r0 = 1: every animation half a frame back
t_block:
    push {r5, r6, r7, r8, r9, lr}
    mov r9, r0
.if !HAS_ANIM
    ldr r1, =JNT_FLAG
    str r0, [r1]
.endif
    ldr r0, [r4, #0x10]
    ldr r12, =CAM_LOAD
    blx r12
    ldr r12, =DRAW_START
    blx r12
    ldr r12, =LOOKAT
    blx r12
    bl t_first
    mov r5, #0
tb_l:
    add r1, r6, r5
    bl t_obj
    mov r7, r0
    mov r8, r9
    bl t_back
    mov r0, r7
    ldr r1, =T_STATUS
    ldr r12, =T_DRAWOBJ
    blx r12
    rsb r8, r9, #0
    bl t_back
    add r5, r5, #1
    cmp r5, #3
    blt tb_l
    ldr r12, =DRAW_END
    blx r12
.if !HAS_ANIM
    ldr r1, =JNT_FLAG
    mov r0, #0
    str r0, [r1]
.endif
    pop {r5, r6, r7, r8, r9, pc}
@ r7 = model, r5 = which (number T_TWO has two animations), r8 = 1: half a frame back, -1: forward again, 0: nothing
t_back:
    cmp r8, #0
    bxeq lr
    ldr r1, [r7, #MODEL_ANMS]
    mov r2, #1
    cmp r5, #T_TWO
    moveq r2, #2
tk_l:
    ldr r3, [r1], #4
    cmp r3, #0
    beq tk_n
    ldr r3, [r3, #4]
    ldr r0, [r3]
    ldr r12, [r3, #8]
    ldrh r12, [r12, #4]
    mov r12, r12, lsl #12       @ its length: half a frame before 0 is the end
    sub r0, r0, r8, lsl #11
    cmp r0, #0
    addlt r0, r0, r12
    cmp r0, r12
    subge r0, r0, r12
    str r0, [r3]
tk_n:
    subs r2, r2, #1
    bne tk_l
    bx lr

@ r6 = number of the first model
t_first:
    ldr r0, [r4]
    ldrh r1, [r4, #4]
    ldr r12, =T_FIRST
    push {lr}
    blx r12
    mov r6, r0
    pop {pc}
t_obj:
    mov r1, r1, lsl #16
    mov r1, r1, lsr #16
    ldr r0, [r4]
    ldr r12, =T_OBJ
    bx r12

@ the animations go on one frame
t_step:
    push {r5, r6, r7, lr}
    bl t_first
    mov r5, #0
ts_l:
    add r1, r6, r5
    bl t_obj
    mov r7, r0
    mov r1, #0
    mov r2, #0x1000
    ldr r12, =T_ANIM
    blx r12
    cmp r5, #T_TWO
    moveq r0, r7
    moveq r1, #1
    moveq r2, #0x1000
    ldreq r12, =T_ANIM
    moveq lr, pc
    bxeq r12
    add r5, r5, #1
    cmp r5, #3
    blt ts_l
    pop {r5, r6, r7, pc}

@ in the main loop, never while the title's overlay is being loaded, and only over the original words
t_patch:
    ldr r2, =TITLE_FN
    ldmia r2, {r0, r1}
    ldr r3, =TITLE_ORIG0
    ldr r12, =TITLE_ORIG1
    cmp r0, r3
    cmpeq r1, r12
    bxne lr
    push {r4, r5, lr}
    mov r4, r2
    ldr r0, =0x46C04778         @ bx pc, nop
    ldr r1, =t_draw
    sub r1, r1, r4
    sub r1, r1, #12
    mov r1, r1, asr #2
    bic r1, r1, #0xFF000000
    orr r1, r1, #0xEA000000
    bl t_put
    pop {r4, r5, pc}
@ r4 = address (8 bytes, the first word at a multiple of 4), r0, r1 = words: with cache maintenance
t_put:
    stmia r4, {r0, r1}
    mov r0, #0
    mcr p15, 0, r4, c7, c10, 1
    add r1, r4, #4
    mcr p15, 0, r1, c7, c10, 1
    mcr p15, 0, r0, c7, c10, 4
    mcr p15, 0, r4, c7, c5, 1
    mcr p15, 0, r1, c7, c5, 1
    bx lr
.if HAS_ANIM
@ anim.s for joints and camera tracks, as field.s "patch" does (whoever comes first). From the start of the game:
@ an animation keeps the address of its calculation when it is loaded
anim_patch:
    push {r4, r5, lr}
    ldr r0, =0x020A8224
    ldr r1, [r0]
    ldr r2, =0x0206EB7C
    cmp r1, r2
    ldreq r1, =ANIM4
    streq r1, [r0]
    ldr r4, =0x02011610
    ldr r3, =0x6A811C0A
    ldr r5, =ANIM4+4
    bl ap_one
    ldr r4, =0x02011638
    ldr r3, =0x6AC11C0A
    ldr r5, =ANIM4+8
    bl ap_one
    ldr r4, =0x02011660
    ldr r3, =0x6B011C0A
    ldr r5, =ANIM4+12
    bl ap_one
    pop {r4, r5, pc}
ap_one:
    ldr r0, [r4]
    cmp r0, r3
    bxne lr
    ldr r0, =0x46C04778
    ldr r1, =0xE51FF004         @ ldr pc, [pc, #-4]
    str r5, [r4, #8]
    mcr p15, 0, r4, c7, c10, 1
    add r2, r4, #8
    mcr p15, 0, r2, c7, c10, 1
    mcr p15, 0, r2, c7, c5, 1
    b t_put
.else
@ NNS anim format table: joint calc -> jnt_half
anim_patch:
    ldr r0, =JNT_TABLE
    ldr r1, [r0]
    ldr r2, =JNT_CALC
    cmp r1, r2
    ldreq r1, =jnt_half
    streq r1, [r0]
    bx lr
.endif
    .ltorg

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
@ inside the VBlank work, and not this cave's own call: bg_late sees to it
    ldr r3, =MV
    ldr r12, [r3, #M_TASKS]
    cmp r12, #0
    ldrne r12, [r3, #M_LATE]
    movne r2, #1
    orrne r12, r12, r2, lsl r6
    strne r12, [r3, #M_LATE]
    ldr r2, [r7]
    ldr r12, =BGSET_CASES
    cmp r6, #7
    addls pc, r12, r6, lsl #2
    pop {r3, r4, r5, r6, r7, pc}
.else
@ called in place of its own ldr r1, [r1, 0x18] and cmp r4, 7. r0 = x, r1 = the work of the layer, r4 = layer
m_set:
    ldr r1, [r1, #0x18]
    ldr r3, =MV
    ldr r12, [r3, #M_MODE]
    ldr r3, [r3, #M_TASKS]
    cmp r12, #0
    cmpne r3, #1
    beq ms_now
    ldr r3, =MV
    ldr r12, [r3, #M_PEND]
    mov r2, #1
    orr r12, r12, r2, lsl r4
    str r12, [r3, #M_PEND]
    pop {r3, r4, r5, r6, r7, pc}
ms_now:
@ inside the VBlank work, and not this cave's own call: bg_late sees to it
    ldr r3, =MV
    ldr r12, [r3, #M_TASKS]
    cmp r12, #0
    ldrne r12, [r3, #M_LATE]
    movne r2, #1
    orrne r12, r12, r2, lsl r4
    strne r12, [r3, #M_LATE]
    ldr r2, [r7]
    cmp r4, #7
    bx lr
@ r0 = layer: write its registers from the work, with the library's own code
bg_hw:
    push {r3, r4, r5, r6, r7, lr}
    mov r4, r0
    ldr r7, =BGW
    ldr r2, [r7]
    mov r5, #0x2C
    mul r6, r4, r5
    add r1, r2, r6
    ldr r0, [r1, #0x14]
    ldr r1, [r1, #0x18]
    cmp r4, #7
    ldr r12, =BGSET_CASES
    bx r12
.endif
    .ltorg
