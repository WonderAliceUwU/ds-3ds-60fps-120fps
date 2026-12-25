@ One pass of the main loop, at 120 Hz with two pictures.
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
@ Site 0x02000DA8 (main loop): `bl STEP`. r0 is its argument.
frame:
    push  {r4-r10, lr}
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
    bl    spr_turn
    ldr   r5, =VCOUNTER
    ldr   r0, =SPEED_REG
    ldr   r0, [r0]
    cmp   r0, #2
    ldreq r0, [r4, #PLAYING - DATA]
    cmpeq r0, #1
    beq   play_frame
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #3
    bne   3f
    mov   r0, #1
    str   r0, [r4, #MODE - DATA]
    ldr   r1, =SPEED_REG
    ldr   r2, [r1]
    cmp   r2, #2
    strne r0, [r1]              @ no 120 Hz any more: back to 60, or every VBlank would be a step
3:
    cmp   r0, #2
    bne   1f
    @ A step is due every 2 VBlanks. Behind by more than a step (a load, or too much to do): count again from here, the
    @ game never catches up either.
    ldr   r1, [r5]
    ldr   r2, [r4, #DUE - DATA]
    sub   r3, r1, r2
    cmp   r3, #2
    movge r2, r1
    add   r2, r2, #2
    str   r2, [r4, #DUE - DATA]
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
    mov   r0, #2                @ asked in every step: a save state does not keep it
    str   r0, [r7]
    ldr   r1, [r4, #MODE - DATA]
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
    pop   {r4-r10, lr}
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
    pop   {r4-r10, lr}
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
    str   r0, [r4, #SENT - DATA]
    pop   {r4-r10, lr}
    bx    lr

@ Site 0x02028E90 (`bl`): the reset of the 3D engine at the start of STEP. When STEP sends nothing the
@ matrices of the last picture have to stay: the logic measures the loading area with them.
start_reset:
    ldr   r12, =DATA
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #3
    ldreq r1, [r12, #P_LATE - DATA]
    cmpeq r1, #0
    bxeq  lr                    @ play: the step sends what it makes
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #2
    bne   1f
    ldr   r1, [r12, #SENT - DATA]
    cmp   r1, #1
    ldreq r1, [r12, #OLD_WAY - DATA]
    cmpeq r1, #0
    bxeq  lr
1:  ldr   r12, =RESET_3D
    bx    r12

@ Site 0x02028EA8 (`bl START_SEND`): at the start of STEP. Nothing to send when it is on the screen. The game sends the 3D
@ from an interrupt while the logic runs. At 120 Hz each picture has to be of one moment: wait.
start_send:
    ldr   r12, =DATA
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #3
    ldreq r1, [r12, #P_LATE - DATA]
    cmpeq r1, #0
    bxeq  lr
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #2
    ldrne r12, =START_SEND
    bxne  r12
    ldr   r1, [r12, #SENT - DATA]
    cmp   r1, #1
    ldreq r1, [r12, #OLD_WAY - DATA]
    cmpeq r1, #0
    bxeq  lr
send_wait:
    push  {r4, lr}
    mov   r4, r0
    ldr   r12, =START_SEND
    blx   r12
    mov   r0, r4
    ldr   r12, =WAIT_SEND
    blx   r12
    pop   {r4, lr}
    bx    lr

@ Site 0x02028F30 (`bl`): the swap of the 3D buffers at the end of STEP.
step_swap:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #3
    beq   play_swap
    cmp   r0, #2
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

@ Play: the picture goes out in the step that makes it, a refresh sooner than the original's order. No time for it: this
@ picture is left out, the last one stays. When that happens often, back to the original's order for a second or more.
play_swap:
    ldr   r0, =VCOUNT
    ldrh  r0, [r0]
    rsbs  r5, r0, #192          @ lines until the next VBlank
    addle r5, r5, #LINES & 0xFF
    addle r5, r5, #LINES & 0xF00
    ldr   r6, [r4, #P_COST - DATA]
    ldr   r7, [r4, #P_LATE - DATA]
    cmp   r7, #0
    bne   2f
    ldr   r2, [r4, #P_MISS - DATA]
    add   r1, r6, #MARGIN
    cmp   r5, r1
    ble   1f
    subs  r2, r2, #1
    movmi r2, #0
    str   r2, [r4, #P_MISS - DATA]
    ldr   r7, =VCOUNTER
    ldr   r7, [r7]
    bl    send_lists
    ldr   r0, =VCOUNT
    ldrh  r0, [r0]
    rsbs  r0, r0, #192
    addle r0, r0, #LINES & 0xFF
    addle r0, r0, #LINES & 0xF00
    ldr   r1, =VCOUNTER
    ldr   r1, [r1]
    cmp   r1, r7
    subeq r0, r5, r0            @ lines it took
    movne r0, #WORST
    sub   r6, r6, #1            @ the worst is forgotten little by little
    cmp   r0, r6
    movlt r0, r6
    str   r0, [r4, #P_COST - DATA]
    mov   r5, #0
    bl    play_used
    b     3b
1:  add   r2, r2, #8
    cmp   r2, #48
    movge r2, #0
    movge r0, #1
    strge r0, [r4, #P_LATE - DATA]
    str   r2, [r4, #P_MISS - DATA]
    subs  r6, r6, #1
    movmi r6, #0
    str   r6, [r4, #P_COST - DATA]
    mov   r5, r6
    bl    play_used
    pop   {r4-r8, lr}           @ nothing sent, no swap: the last picture stays
    bx    lr
2:  ldr   r2, [r4, #P_QUIET - DATA]
    cmp   r6, #100              @ a load may have left a number that means nothing
    movgt r6, #100
    cmp   r6, #56               @ not measured this way: what is known of it gets old, or there is no way back
    subgt r6, r6, #1
    str   r6, [r4, #P_COST - DATA]
    add   r1, r6, #MARGIN + SPARE
    cmp   r5, r1
    addgt r2, r2, #1
    movle r2, #0
    cmp   r2, #120
    movge r2, #0
    strge r2, [r4, #P_LATE - DATA]
    str   r2, [r4, #P_QUIET - DATA]
    b     3b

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
wait_2:
    ldr   r4, =VCOUNT
    ldr   r5, =IE
    mrs   r6, cpsr
    orr   r0, r6, #0x80
    msr   cpsr_c, r0
    ldr   r1, =0x228            @ line 2, interrupt on, the VBlank one stays on. At line 0 they may be the old ones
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
2:  mov   r1, #8
    strh  r1, [r4, #-2]
    ldr   r1, [r5]
    bic   r1, r1, #4
    str   r1, [r5]
    mov   r1, #4
    str   r1, [r5, #4]
    msr   cpsr_c, r6
9:  pop   {r4-r6, lr}
    bx    lr

@ The same in play, before each half: r0 = 0 half 1, 4 the whole step
late_play:
    push  {r4-r6, lr}
    ldr   r1, [r4, #P_LATE - DATA]
    cmp   r1, #0
    addeq r1, r4, #P_USED - DATA
    ldreq r1, [r1, r0]
    cmpeq r1, r1
    bne   9b
    cmp   r1, #LINES_PLAY
    bgt   9b
    ldr   r1, =VCOUNT
    ldrh  r1, [r1]
    sub   r1, r1, #192
    cmp   r1, #66               @ 192 to 257
    blo   wait_2
    b     9b

@ Lines since T0, the start of this half, + r5, into its worst of late
play_used:
    push  {r3, lr}
    bl    lines_left
    ldr   r1, [r4, #T0 - DATA]
    sub   r1, r1, r0
    add   r1, r1, r5
    cmp   r1, #WORST
    movgt r1, #WORST
    ldr   r0, [r4, #HALF - DATA]
    cmp   r0, #1
    add   r2, r4, #P_USED - DATA
    addne r2, r2, #4
    ldr   r0, [r2]
    sub   r0, r0, #1
    cmp   r1, r0
    movlt r1, r0
    str   r1, [r2]
    pop   {r3, lr}
    bx    lr

swap:
    ldr   r0, =SWAP_REG
    mov   r1, #3
    str   r1, [r0]
    bx    lr

@ Sends the lists as they are in memory now.
@ A cartridge read and the 3D sending cannot overlap (the SDK stops the machine): the game holds its reads while it
@ sends, and so does this. The reads left for the step stay the same.
send_lists:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    ldr   r12, =RESET_3D
    blx   r12
    ldr   r6, =STREAM
    ldr   r6, [r6]
    ldrb  r5, [r6, #0x53]
    mov   r0, r6
    ldr   r12, =STREAM_STOP
    blx   r12
    ldr   r0, =RENDER
    ldr   r0, [r0]
    bl    send_wait
    cmp   r5, #0
    beq   1f
    mrs   r7, cpsr
    orr   r0, r7, #0x80
    msr   cpsr_c, r0
    mov   r0, #1
    strb  r0, [r6, #0x53]
    mov   r0, r6
    ldr   r12, =STREAM_NEXT
    blx   r12
    msr   cpsr_c, r7
1:  mov   r0, #1
    str   r0, [r4, #SENT - DATA]
    pop   {r4-r8, lr}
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
    ldr   r2, =SAVE_END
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
    ldr   r0, =REC_A
    str   r0, [r4, #REC_C - DATA]
    ldr   r0, =REC_B
    str   r0, [r4, #REC_O - DATA]
    mov   r0, #1
    str   r0, [r4, #RHYTHM - DATA]
    bx    lr

@ Site 0x0209F0B0 (VBLANK_SYNC, first instruction). Fades and page changes wait for the VBlank in loops of their own
@ in the middle of a step: at 120 Hz each of those waits is two.
sync:
    ldr   r12, =DATA
    ldr   r0, [r12, #MODE - DATA]
    cmp   r0, #2
    ldrge r0, =STEP_SYNCED
    cmpge r0, lr
    bne   1f
sync_once:
    push  {r3, lr}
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

@ Site 0x0209EFDC (first instruction): the VBlank interrupt. The game's own only marks that it came.
vblank:
    ldr   r0, =VCOUNTER
    ldr   r1, [r0]
    add   r1, r1, #1
    str   r1, [r0]
    ldr   r0, =0x027E3FF8
    ldr   r1, [r0]
    orr   r1, r1, #1
    str   r1, [r0]
    bx    lr

@ Site 0x02077594: `b` instead of `bx lr`, the end of the SDK's restore of the divider when a thread comes back.
@ The music thread may cut the main one between "the division is done" and reading it. The restore starts the division
@ again and does not wait: on a DS the way back takes longer, with the ARM9 at x3 or x4 it does not, and the game reads
@ half a result (seen in Ultimate Spider-Man, which has the same code). Wait here.
div_ready:                      @ r1 = square root control, 0x040002B0
    ldrh  r0, [r1, #-0x30]      @ divider control
    tst   r0, #0x8000
    ldrheq r0, [r1]
    tsteq r0, #0x8000
    bne   div_ready
    bx    lr
    .ltorg
