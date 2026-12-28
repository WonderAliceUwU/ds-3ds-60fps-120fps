@ One pass of the main loop, at 120 Hz.
@
@ In play (MODE 3) a pass is half a step of the original and one picture: 120 steps a second, see steps.s. The rest of
@ this file's work is for menus, dialogues and pauses (MODE 2), a step of the original and two pictures:
@
@ The game runs 60 fixed steps a second, 1 VBlank each. It keeps them. While the display refreshes at 120 Hz a step
@ has two VBlanks. STEP sends the 3D of step k-1, runs the logic of step k and fills the draw lists. Here:
@   first:  STEP without its sending, k-1 is on the screen already. In its end, just before the swap, the lists of step
@           k are sent with everything halfway between k-1 and k (blend.s), then it is all put back
@   second: the lists of step k are sent as they are
@ so the screen shows k-1, k-1/2, k, k+1/2... and a button is seen one refresh after the step that read it, where the
@ original takes two. Nothing the logic reads changes: it is the original game's, step by step.
@ No time for the halfway picture before the first VBlank: only the whole one, still by the second. When that happens
@ often (ARM9 at x1) the order changes to the other way: STEP sends k-1 itself, and the halfway picture of k goes in
@ the second VBlank. That needs less time in the first and shows buttons one refresh later.
@
@ Site 0x0200095C (main loop): `bl STEP`. r0 is its argument.
frame:
    push  {r4-r8, lr}
    mov   r8, r0
    ldr   r4, =DATA
    ldr   r0, [r4]
    ldr   r1, =MAGIC
    cmp   r0, r1
    blne  init
    bl    patch_itcm
    bl    spr_turn
    ldr   r5, =VCOUNTER
    ldr   r6, =SYNC_FLAGS
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #2
    bne   7f
    ldr   r1, [r4, #IN_PLAY - DATA]
    cmp   r1, #2
    ldrge r1, [r4, #REST - DATA]
    rsbsge r1, r1, #0
    blt   8f                    @ not in play, or resting
    mov   r0, #1
    str   r0, [r4, #PHASE - DATA]   @ LEVEL_UPDATE turns it to 0
    mov   r0, #0
    str   r0, [r4, #LATE - DATA]
    str   r0, [r4, #PUSHED - DATA]
    mov   r0, #3
    str   r0, [r4, #MODE - DATA]
7:  cmp   r0, #3
    bne   1f
    @ Half a step is due every VBlank. One missing: the game's own catch-up makes two in this pass and draws one.
    ldr   r1, [r5]
    ldr   r2, [r4, #DUE - DATA]
    subs  r3, r1, r2
    movmi r3, #0
    cmp   r3, #16
    movgt r2, r1
    movgt r3, #0
    ldr   r12, [r4, #LATE - DATA]
    cmp   r3, #1
    movlt r0, #0
    movge r0, #1
    addge r2, r2, #1
    addge r12, r12, #4
    sublt r12, r12, #1
    cmp   r12, #0
    movlt r12, #0
    str   r12, [r4, #LATE - DATA]
    add   r2, r2, #1
    str   r2, [r4, #DUE - DATA]
    strb  r0, [r6, #4]
    strb  r0, [r6, #8]
    b     1f
8:  @ At 120 Hz the game's own catch-up (a second, undrawn step after two late syncs) would count a VBlank as a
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
1:  bl    lines_left
    str   r0, [r4, #T0 - DATA]
    mov   r0, #1
    str   r0, [r4, #IN_STEP - DATA]
    mov   r0, r8
    ldr   r12, =STEP
    blx   r12
    mov   r0, #0
    str   r0, [r4, #IN_STEP - DATA]

    ldr   r7, =SPEED_REG
    ldr   r0, [r7]
    cmp   r0, #2
    bne   back_to_60            @ no 120 Hz here: the original game
    ldr   r0, =VIDEO            @ a video: 15 pictures a second and less than 60 steps, what goes with it counts steps
    ldr   r0, [r0]
    cmp   r0, #0
    bne   back_to_60
    mov   r0, #2                @ asked in every step: a save state does not keep it
    str   r0, [r7]
    ldr   r2, [r4, #PLAYED - DATA]
    mov   r1, #0
    str   r1, [r4, #PLAYED - DATA]
    ldr   r1, [r4, #MODE - DATA]
    cmp   r1, #3
    beq   play
    ldr   r3, [r4, #IN_PLAY - DATA]
    cmp   r2, #0
    addne r3, r3, #1
    moveq r3, #0
    str   r3, [r4, #IN_PLAY - DATA]
    ldr   r3, [r4, #REST - DATA]
    subs  r3, r3, #1
    strge r3, [r4, #REST - DATA]
    cmp   r1, #2
    beq   1f
    str   r0, [r4, #MODE - DATA]
    ldr   r0, [r5]
    str   r0, [r4, #DUE - DATA]
    b     forget
1:  ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #0
    bne   2f                    @ this step is whole on the screen already
    ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
    subs  r0, r0, r1
    bpl   5f                    @ the step took its two VBlanks: no time for another picture

    bl    spr_show              @ halfway sprites
    ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    beq   3f
    bl    blend_all
    bl    send_lists
    bl    restore_all
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    b     4f
3:  bl    send_lists
4:  bl    swap
    bl    spr_build
    bl    sync_once
    bl    spr_show
    bl    late_buttons
    pop   {r4-r8, lr}
    bx    lr

5:  bl    spr_build
    bl    spr_show
    ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    bne   forget                @ this step has not been noted
    b     keep

2:  bl    spr_build
    bl    spr_show
6:  ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
    subs  r0, r0, r1
    bpl   keep
    bl    sync_once
    b     6b
keep:
    pop   {r4-r8, lr}
    bx    lr

@ After half a step. r2: the level went on
play:
    cmp   r2, #0
    beq   1f                    @ a pause, a dialogue, the end of the level
    ldr   r0, [r4, #LATE - DATA]
    cmp   r0, #TOO_LATE
    ldrge r0, [r4, #PHASE - DATA]
    cmpge r0, #1
    blt   play_end
    ldr   r0, [r4, #REST_N - DATA]  @ the ARM9 is not fast enough here: whole steps for a while, longer each time
    str   r0, [r4, #REST - DATA]
    mov   r0, r0, lsl #1
    cmp   r0, #REST_MAX
    movgt r0, #REST_MAX
    str   r0, [r4, #REST_N - DATA]
1:  mov   r0, #2
    str   r0, [r4, #MODE - DATA]
    str   r0, [r4, #PHASE - DATA]
    mov   r0, #0
    str   r0, [r4, #IN_PLAY - DATA]
    ldr   r0, [r5]
    str   r0, [r4, #DUE - DATA]
    b     forget

@ Play, after half a step and its VBlank. SENT 1: the half just made was sent in its own time, the next one can wait for
@ fresher buttons. 0: STEP sends each half at the start of the next one, as the original. With time enough for a while,
@ send this one now, and let the game catch up the VBlank it takes.
play_end:
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #0
    bne   1f
    ldr   r0, [r4, #USED - DATA]
    ldr   r1, [r4, #COST - DATA]
    add   r0, r0, r1
    ldr   r2, [r4, #SOON - DATA]
    cmp   r0, #WORST
    movge r2, #SOON_N
    subs  r2, r2, #1
    movmi r2, #0
    str   r2, [r4, #SOON - DATA]
    bpl   2f
    bl    send_lists
    bl    swap
    bl    sync_once
    b     2f
1:  bl    late_buttons
2:  pop   {r4-r8, lr}
    bx    lr

back_to_60:
    mov   r0, #2
    str   r0, [r4, #PHASE - DATA]
    mov   r0, #0
    str   r0, [r4, #IN_PLAY - DATA]
    ldr   r0, [r4, #MODE - DATA]
    mov   r1, #1
    cmp   r0, #2
    str   r1, [r4, #MODE - DATA]
    strge r1, [r7]
@ Nothing to blend from in the next step.
forget:
    mov   r0, #0
    str   r0, [r4, #NODES_N - DATA]
    str   r0, [r4, #SHAD_N - DATA]
    str   r0, [r4, #SENT - DATA]
    pop   {r4-r8, lr}
    bx    lr

@ Site 0x0204AFA4 (first instruction): the reset of the 3D engine at the start of STEP. When STEP sends nothing the
@ matrices of the last picture have to stay: the logic measures the loading area with them.
start_reset:
    ldr   r12, =DATA
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #2
    blt   1f
    ldr   r2, [r12, #SENT - DATA]
    cmp   r2, #1
    bne   1f
    cmp   r1, #3
    ldrne r1, [r12, #OLD_WAY - DATA]
    cmpne r1, #0
    bxeq  lr
1:  ldr   r12, =RESET_3D
    bx    r12

@ Site 0x0204BD48 (START_SEND, first instruction): at the start of STEP. Nothing to send when it is on the screen.
start_send:
    ldr   r12, =DATA
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #2
    blt   1f
    ldr   r2, [r12, #SENT - DATA]
    cmp   r2, #1
    bne   1f
    cmp   r1, #3
    ldrne r1, [r12, #OLD_WAY - DATA]
    cmpne r1, #0
    bxeq  lr
1:    push  {lr}
    ldr   r12, =START_SEND + 4
    bx    r12

@ Site 0x0204AF90 (first instruction): the swap of the 3D buffers at the end of STEP.
step_swap:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #2
    bgt   play_swap
    ldreq r0, [r4, #IN_STEP - DATA]
    cmpeq r0, #1
    bne   3f
    bl    spr_match
    bl    spr_build
    ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    bne   old_way
    bl    lines_left
    mov   r6, r0
    bl    blend_all             @ notes the step for the next one, too
    bl    lines_left
    mov   r5, r0
    sub   r1, r6, r0
    str   r1, [r4, #BLEND_T - DATA]
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #1
    beq   1f
    bl    restore_all           @ STEP has sent step k-1 itself
    b     3f
1:  ldr   r1, [r4, #COST - DATA]
    add   r1, r1, #MARGIN
    ldr   r2, [r4, #MISSES - DATA]
    cmp   r5, r1
    movgt r7, #0                @ time for the halfway picture
    movle r7, #1
    subgt r2, r2, #1
    addle r2, r2, #8
    cmp   r2, #0
    movlt r2, #0
    cmp   r2, #48
    movge r2, #0
    movge r0, #1
    strge r0, [r4, #OLD_WAY - DATA]
    str   r2, [r4, #MISSES - DATA]
    cmp   r7, #0
    blne  restore_all           @ none: the whole one now
    bl    send_lists
    str   r7, [r4, #SENT - DATA]
    cmp   r7, #0
    bleq  restore_all
    bl    lines_left
    sub   r1, r5, r0
    ldr   r2, [r4, #COST - DATA]
    sub   r2, r2, #1
    cmp   r1, r2
    movlt r1, r2
    cmp   r1, #WORST
    movgt r1, #WORST            @ a load: forget it in a second or two
    str   r1, [r4, #COST - DATA]
    ldr   r1, [r4, #T0 - DATA]
    sub   r1, r1, r0
    ldr   r2, [r4, #USED - DATA]
    sub   r2, r2, #4
    cmp   r1, r2
    movlt r1, r2
    cmp   r1, #WORST
    movgt r1, #WORST            @ a load: forget it in a second or two
    str   r1, [r4, #USED - DATA]
3:  bl    swap
    pop   {r4-r8, lr}
    bx    lr

@ Play: the half that ends is sent now, in its own time, and not at the start of the next one.
play_swap:
    ldr   r0, [r4, #IN_STEP - DATA]
    cmp   r0, #1
    bne   3b
    bl    lines_left
    ldr   r1, =LINES
    add   r5, r0, r1            @ this half's VBlank is the one after DUE - 1
    ldr   r1, [r4, #SENT - DATA]
    cmp   r1, #1
    bne   2f
    ldr   r1, [r4, #COST - DATA]
    add   r1, r1, #MARGIN
    cmp   r5, r1
    ble   4f
    bl    send_lists
    bl    lines_left
    ldr   r1, =LINES
    add   r0, r0, r1
    sub   r1, r5, r0
    ldr   r2, [r4, #COST - DATA]
    sub   r2, r2, #1
    cmp   r1, r2
    movlt r1, r2
    cmp   r1, #WORST
    movgt r1, #WORST
    str   r1, [r4, #COST - DATA]
    mov   r5, r0
2:  ldr   r1, [r4, #T0 - DATA]  @ T0 is from DUE - 1 too
    ldr   r2, =LINES
    add   r1, r1, r2
    sub   r1, r1, r5
    ldr   r2, [r4, #USED - DATA]
    sub   r2, r2, #1
    cmp   r1, r2
    movlt r1, r2
    cmp   r1, #WORST
    movgt r1, #WORST
    str   r1, [r4, #USED - DATA]
    b     3b
4:  mov   r0, #0                @ no time: STEP sends it, nothing new to swap to
    str   r0, [r4, #SENT - DATA]
    mov   r0, #SOON_N
    str   r0, [r4, #SOON - DATA]
    pop   {r4-r8, lr}
    bx    lr

@ The old way goes on until two seconds of steps in a row would have had time for the new one.
old_way:
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    bl    lines_left
    ldr   r1, [r4, #BLEND_T - DATA]
    add   r1, r1, #MARGIN + SPARE
    ldr   r2, [r4, #QUIET - DATA]
    cmp   r0, r1
    addgt r2, r2, #1
    movle r2, #0
    cmp   r2, #120
    movge r2, #0
    strge r2, [r4, #OLD_WAY - DATA]
    str   r2, [r4, #QUIET - DATA]
    blge  blend_all             @ only to note the step
    ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    bleq  restore_all
    b     3b

@ The main loop reads the buttons after this. The emulator renews them when a refresh starts, 71 lines after the
@ VBlank that starts a step. When the steps of late leave that much time, wait for it: they are seen a refresh sooner.
@ It sleeps until the line counter's interrupt (the game does not use it).
late_buttons:
    push  {r4-r6, lr}
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #1
    bne   9f
    ldr   r0, [r4, #USED - DATA]
    cmp   r0, #LINES_LATE
    bgt   9f
    bl    lines_left            @ of the step that ends: the second VBlank is at -263
    cmn   r0, #LINES_NOW
    blt   9f                    @ the refresh is about to start or has
    ldr   r4, =VCOUNT
    ldr   r5, =IE
    mrs   r6, cpsr
    orr   r0, r6, #0x80
    msr   cpsr_c, r0
    ldrh  r1, [r4, #-2]         @ the VBlank and the HBlank ones stay as they are: the title's background needs the second
    and   r1, r1, #0x18
    orr   r1, r1, #0x220        @ line 2, interrupt on. At line 0 they may be the old ones
    strh  r1, [r4, #-2]
    ldr   r1, [r5]
    orr   r1, r1, #4
    str   r1, [r5]
1:  ldrh  r1, [r4]
    sub   r1, r1, #2
    cmp   r1, #190
    blo   2f
    mov   r1, #0
    mcr   p15, 0, r1, c7, c0, 4 @ any interrupt wakes it, also while they are held
    msr   cpsr_c, r6
    nop
    msr   cpsr_c, r0
    b     1b
2:  ldrh  r1, [r4, #-2]
    and   r1, r1, #0x18
    strh  r1, [r4, #-2]
    ldr   r1, [r5]
    bic   r1, r1, #4
    str   r1, [r5]
    mov   r1, #4
    str   r1, [r5, #4]
    msr   cpsr_c, r6
9:  pop   {r4-r6, lr}
    bx    lr

swap:
    ldr   r0, =SWAP_REG
    mov   r1, #3
    str   r1, [r0]
    bx    lr

@ Sends the lists as they are in memory now.
@ The SDK stops the machine if a DMA from the cartridge runs when one to the 3D starts: wait for it first.
send_lists:
    push  {r4, lr}
    ldr   r4, =DATA
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    bl    cart_wait
    ldr   r12, =RESET_3D
    blx   r12
    ldr   r0, =RENDER
    ldr   r0, [r0]
    mov   r1, #1
    str   r1, [r4, #NOW - DATA]
    ldr   r12, =START_SEND      @ waits (send_wait)
    blx   r12
    mov   r0, #0
    str   r0, [r4, #NOW - DATA]
    mov   r0, #1
    str   r0, [r4, #SENT - DATA]
    pop   {r4, lr}
    bx    lr

cart_wait:
    ldr   r1, =DMA0_CNT
1:  mov   r2, #3
    mov   r3, r1
2:  ldr   r0, [r3], #12
    mov   r0, r0, lsr #27       @ on, and started by the cartridge
    and   r0, r0, #0x17
    cmp   r0, #0x15
    beq   1b
    subs  r2, r2, #1
    bne   2b
    bx    lr

@ r0 = scanlines left until the first VBlank of the step (DUE - 1), negative once it is past
lines_left:
    ldr   r1, =VCOUNTER
    ldr   r3, =VCOUNT
1:  ldr   r2, [r1]
    ldrh  r0, [r3]
    ldr   r12, [r1]
    cmp   r2, r12
    bne   1b
    ldr   r1, =LINES
    subs  r0, r0, #192
    addmi r0, r0, r1
    ldr   r3, =DUE
    ldr   r3, [r3]
    sub   r3, r3, #1
    sub   r2, r3, r2
    mul   r3, r2, r1
    sub   r0, r3, r0
    bx    lr

@ First call.
init:
    mov   r0, #0
    ldr   r2, =DATA_END
    mov   r3, r4
1:  str   r0, [r3], #4
    cmp   r3, r2
    blo   1b
    str   r1, [r4]
    mov   r0, #1
    str   r0, [r4, #MODE - DATA]
    mov   r0, #2
    str   r0, [r4, #PHASE - DATA]
    mov   r0, #REST_MIN
    str   r0, [r4, #REST_N - DATA]
    ldr   r0, =NODES_A
    str   r0, [r4, #NODES_C - DATA]
    ldr   r0, =NODES_B
    str   r0, [r4, #NODES_OC - DATA]
    ldr   r0, =SHAD_A
    str   r0, [r4, #SHAD_C - DATA]
    ldr   r0, =SHAD_B
    str   r0, [r4, #SHAD_OC - DATA]
    ldr   r0, =REC_A
    str   r0, [r4, #REC_C - DATA]
    ldr   r0, =REC_B
    str   r0, [r4, #REC_O - DATA]
    mov   r0, #1
    str   r0, [r4, #RHYTHM - DATA]
    bx    lr

@ Site 0x02038C24 (VBLANK_SYNC, first instruction). Fades and page changes wait for the VBlank in loops of their own
@ in the middle of a step: at 120 Hz each of those waits is two.
sync:
    ldr   r12, =DATA
    ldr   r0, =STEP_SYNCED
    cmp   r0, lr
    bne   1f
sync_once:
    push  {lr}
    ldr   pc, =VBLANK_SYNC + 4
1:  ldr   r0, [r12, #MODE - DATA]
    cmp   r0, #2
    blt   sync_once
    ldr   r0, [r12, #DUE - DATA]
    add   r0, r0, #2
    str   r0, [r12, #DUE - DATA]
    push  {r4, lr}
    bl    sync_once
    bl    sync_once
    pop   {r4, lr}
    bx    lr

@ Site 0x0204BD78 (START_SEND): `bl SEND_LISTS`. The game sends the 3D from an interrupt while the logic of the next
@ step already writes the bones and the shadows it is sending. At 120 Hz each picture has to be of one moment: wait.
send_wait:
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =SEND_LISTS
    blx   r12
    ldr   r1, =DATA
    ldr   r2, [r1, #NOW - DATA]
    ldr   r1, [r1, #MODE - DATA]
    cmp   r2, #1
    cmpne r1, #2
    moveq r0, r4
    ldreq r12, =WAIT_SEND
    blxeq r12
    pop   {r4, lr}
    bx    lr

@ Site 0x02038DD0 (VBlank interrupt): `bl` instead of `ldr r0, [r5, #0x30]`, how many functions it has to call. They count
@ time in VBlanks: the clock of the videos and the phase of a wave effect. At 120 Hz they are called in one of two.
vblank_calls:
    ldr   r0, [r5, #0x30]
    ldr   r1, =DATA
    ldr   r2, [r1, #MODE - DATA]
    cmp   r2, #2
    bxlt  lr
    ldr   r2, [r1, #VB_ODD - DATA]
    eors  r2, r2, #1
    str   r2, [r1, #VB_ODD - DATA]
    movne r0, #0
    bx    lr

@ Site 0x0200122C: `b`, was `ldrh r1, [r0, #0x18]`: the background of the title, a wave that goes up a line a step.
@ In the second refresh of a step each line goes halfway to the next one. r2 is the caller's.
wave_half:
    ldrh  r1, [r0, #0x18]
    ldr   r3, =DATA
    ldr   r12, [r3, #MODE - DATA]
    cmp   r12, #2
    blt   1f
    ldr   r12, [r3, #VB_ODD - DATA]
    cmp   r12, #0
    ldrheq r3, [r0, #0x1A]
    subeq r3, r3, r1
    moveq r3, r3, lsl #24
    addeq r1, r1, r3, asr #25
1:  ldr   pc, =0x02001230

@ Site 0x02051628: `b` instead of `bx lr`, the end of the SDK's restore of the divider when a thread comes back.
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
