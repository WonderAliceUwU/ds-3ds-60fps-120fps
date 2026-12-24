@ The picture in between. The game keeps its 60 steps a second; at 120 Hz a step lasts two VBlanks:
@
@   VBlank S                      S+1                       S+2
@   | step, draw it half way      | draw the real state     |
@   |                             | shows: half way         | shows: the real state (as the original)
@
@ RENDER: site 0x0204D5EC (ARM bl), was `bl 0x0204D46C`: the main loop's drawing phase, which calls the draw
@ function of every object in the list r0. It is run twice: first with what is drawn half way (MODE 1), and then as
@ it is (MODE 0). What objects change in themselves while they draw is put back after the first time.
@ - Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had. Anywhere else the game is the original.
@ - A step that has no time left for two drawings before the VBlank leaves the first one out (MODE 2: only takes note).
RENDER:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    ldr   r5, =0x04FFFA80
    mov   r7, r0
    ldr   r0, [r5]
    cmp   r0, #2
    bne   off
    ldr   r1, =0x0203BD34         @ scene
    ldrh  r1, [r1]
    cmp   r1, #3                  @ a level
    ldreq r2, =0x13C              @ and the object that is its camera
    beq   1f
    cmp   r1, #9                  @ the world map
    ldreq r2, =0x142
    mvnne r2, #0                  @ menus and the rest have none
    cmp   r1, #0x140              @ the minigames, and the way to them, have their own (minigames.s)
    bge   mg
1:  str   r2, [r4, #CAMID]
    ldr   r1, =0x02085A7C         @ which player this console shows, and wireless
    ldr   r1, [r1]
    cmp   r1, #0
    ldreq r1, =0x020887FC
    ldrbeq r1, [r1]
    cmpeq r1, #0
    bne   off
    ldr   r1, =0x0208FE90         @ the main heap: its last free block has to hold the buffers (270 KB free or more in
    ldr   r1, [r1]                @ every level, where 32 are needed). What they hold may be lost between two steps
    cmp   r1, #0
    ldrne r1, [r1, #0x28]
    cmpne r1, #0
    beq   off
    ldr   r2, [r1, #4]
    add   r1, r1, #16
    add   r2, r2, r1
    ldr   r3, =0x023E0000
    cmp   r2, r3
    bne   off
    ldr   r2, =BUF
    cmp   r1, r2
    bhi   off
    ldr   r6, =0x027FFC3C         @ VBlanks since power-on
    mov   r0, #2
    str   r0, [r5]                @ in every step: a saved state does not bring it back
    ldr   r1, [r4, #HZ]
    cmp   r1, #0
    bne   1f
    mov   r1, #1                  @ first step: the display changes at the next VBlank, and there is nothing before it
    str   r1, [r4, #HZ]
    str   r1, [r4, #LINES]
    mov   r1, #40
    str   r1, [r4, #OVER]
    ldr   r1, [r6]                @ (still at 60: this step ends at the next VBlank)
    sub   r1, r1, #1
    str   r1, [r4, #SV]
    mov   r1, #0
    str   r1, [r4, #SCUR]
    str   r1, [r4, #MCUR]
    str   r1, [r4, #ACUR]
    b     3f
1:  ldr   r1, [r6]
    ldr   r2, [r4, #SV]
    cmp   r1, r2                  @ the step alone took more than one VBlank
    bne   3f
    ldr   r1, [r4, #EARLY]        @ something was drawn before its time (new objects do): it would be in one drawing only
    cmp   r1, #0
    bne   3f
    bl    CLOCK                   @ lines left to the VBlank, against what the drawing took last time
    ldr   r1, [r4, #SV]
    add   r1, r1, #1
    ldr   r2, =263
    mul   r3, r1, r2
    sub   r3, r3, r0
    ldr   r1, [r4, #LINES]
    add   r1, r1, #12
    cmp   r1, r3
    ldrle r3, [r4, #OVER]         @ and the second drawing has one VBlank less what showing the first one takes
    addle r1, r1, r3
    ldrle r3, =263
    cmple r1, r3
    mov   r0, #2
    bgt   3f
    mov   r0, #1
3:  mov   r8, r0                  @ 1: half way first. 2: only take note of this step
    bl    SWAPREC
    str   r8, [r4, #MODE]
    bl    BGNOTE
    cmp   r8, #1
    movne r0, #0                  @ LATER does not wait after a step without its picture in between, nor for a while
    strne r0, [r4, #START]        @ after one that left it out for having waited
    ldrne r1, [r4, #WAITED]
    ldrne r2, [r4, #EARLY]
    cmpne r1, r2                  @ (waited, and nothing was drawn early)
    movhi r0, #400
    strhi r0, [r4, #USED]
    cmp   r8, #1
    bne   4f
    bl    RUN
    bl    CLOCK
    ldr   r1, [r4, #START]
    sub   r0, r0, r1              @ lines from the buttons to here: the most of late, forgotten line by line
    ldr   r1, [r4, #USED]
    sub   r1, r1, #1
    cmp   r0, #264                @ (more is no count: START is not of this step, as after loading a state)
    movhs r0, r1
    cmp   r0, r1
    movlt r0, r1
    str   r0, [r4, #USED]
    mov   r0, #1
    str   r0, [r4, #START]
    bl    SHOW
    mov   r0, #0
    str   r0, [r4, #MODE]
    bl    CLOCK
    ldr   r1, [r4, #SV]
    add   r1, r1, #1
    ldr   r2, =263
    mul   r3, r1, r2
    sub   r0, r0, r3
    str   r0, [r4, #OVER]
4:  bl    RUN
    mov   r0, #0
    str   r0, [r4, #MODE]
    str   r0, [r4, #EARLY]
    cmp   r8, #2                  @ a step without its picture in between lasts whole 1/60ths, as in the original: it
    bne   5f                      @ has to end after an odd number of VBlanks, as the loop waits for one more
    ldr   r0, [r6]
    ldr   r1, [r4, #SV]
    sub   r0, r0, r1
    tst   r0, #1
    bleq  WAITVB
5:  ldr   r0, =0x020859B8         @ the lower screen's layers, for LOWHALF in the next step
    ldr   r1, =DATA + LOWLAST
    mov   r2, #32
    bl    COPY
    ldr   r0, [r6]                @ the loop now waits for the next VBlank: the next step starts there
    add   r0, r0, #1
    str   r0, [r4, #SV]
    pop   {r4-r11, pc}
off:
    mov   r0, #0
    str   r0, [r4, #START]
    str   r0, [r4, #HZ]
    str   r0, [r4, #MODE]
    ldr   r0, [r5]
    cmp   r0, #2
    moveq r0, #1
    streq r0, [r5]
mg: mov   r0, r7
    pop   {r4-r11, lr}
    ldr   pc, =0x0204D46C

@ RUN: calls every object's draw function, as 0x0204D46C does with the list r7. In MODE 1 the object's memory is kept
@ before and put back after (all of it, or the start and the end of those over SAVEMAX bytes: the size is in the heap's
@ header of its block).
RUN:
    push  {r4-r6, r8-r11, lr}
    bl    CLOCK
    mov   r11, r0
    ldr   r5, [r7]
1:  ldr   r1, =0x0208FB08         @ object being called
    str   r5, [r1]
    cmp   r5, #0
    bne   4f
    bl    CLOCK
    sub   r0, r0, r11
    str   r0, [r4, #LINES]        @ what it took, for the next step
    pop   {r4-r6, r8-r11, pc}
4:  ldr   r8, [r5, #8]
    ldr   r10, [r5, #4]
    mov   r9, #0
    ldr   r0, [r4, #MODE]
    cmp   r0, #0
    beq   3f
    ldrh  r1, [r8, #0xC]
    ldr   r2, [r4, #CAMID]        @ the camera
    cmp   r1, r2
    bne   2f
    bl    CAMERA
2:  ldr   r0, [r4, #MODE]
    cmp   r0, #1
    bne   3f
    ldrh  r1, [r8, #-0x10]
    ldr   r2, =0x5544             @ "DU": a block in use
    cmp   r1, r2
    ldreq r9, [r8, #-0xC]
    mov   r5, r8
    cmp   r9, #SAVEMAX
    bls   5f
    mov   r0, r8                  @ the scene and the map of tiles are bigger: their start (the scene's texts that fall
    ldr   r1, =SAVE + 0x400       @ count there) and their end have what drawing counts. Not more of the start: the big
    mov   r2, #STARTSAVE          @ coins at +0x150 begin their turn while they are drawn, told by a flag they take away
    bl    COPY
    add   r5, r8, r9
    sub   r5, r5, #0x400
    mov   r9, #0x400
5:  mov   r0, r5
    ldr   r1, =SAVE
    mov   r2, r9
    bl    COPY
    cmp   r9, #0x78               @ kept from its start?
    cmphs r8, r5
    ldreq r0, [r4, #CAMID]
    ldreq r1, =0x13C
    cmpeq r0, r1
    bleq  ACTOR
3:  ldr   r2, [r7, #0xC]          @ pointer to member: the list's own
    ldr   r1, [r7, #8]
    add   r0, r8, r2, asr #1
    tst   r2, #1
    ldrne r2, [r0]
    ldrne r1, [r2, r1]
    blx   r1
    ldr   r0, =SAVE
    mov   r1, r5
    mov   r2, r9
    bl    COPY
    cmp   r9, #0
    cmpne r5, r8
    movne r1, r8                  @ (r0: after the end, its start)
    movne r2, #STARTSAVE
    blne  COPY
    ldrh  r1, [r8, #0xC]
    ldr   r2, [r4, #CAMID]
    cmp   r1, r2
    ldreq r0, [r4, #MODE]
    cmpeq r0, #1
    bleq  CAMBACK
    mov   r5, r10
    b     1b

@ CLOCK: r0 now, in lines of the screen (263 to a VBlank), from the count of VBlanks at r6. Changes r0-r3.
CLOCK:
    ldr   r3, =0x04000006
1:  ldr   r0, [r6]
    ldrh  r1, [r3]
    ldr   r2, [r6]
    cmp   r0, r2
    bne   1b
    subs  r1, r1, #192            @ the count goes up at line 192
    addmi r1, r1, #256
    addmi r1, r1, #7
    ldr   r2, =263
    mla   r0, r2, r0, r1
    bx    lr

@ COPY: r2 bytes (a multiple of 4) from r0 to r1.
COPY:
    push  {r3-r10}
1:  subs  r2, r2, #32
    ldmiahs r0!, {r3-r10}
    stmiahs r1!, {r3-r10}
    bhs   1b
    adds  r2, r2, #32
2:  ldrne r3, [r0], #4
    strne r3, [r1], #4
    subsne r2, r2, #4
    bne   2b
    pop   {r3-r10}
    bx    lr

@ WAITVB: waits for the next VBlank.
WAITVB:
    push  {r5, lr}
    ldr   r5, =0x020859A4         @ what to do after the wait: it belongs to the step
    ldr   r0, [r5]
    str   r0, [r4, #AFTER]
    mov   r0, #0
    str   r0, [r5]
    ldr   r12, =0x020058C0        @ wait for the VBlank
    blx   r12
    ldr   r0, [r4, #AFTER]
    str   r0, [r5]
    pop   {r5, pc}

@ SHOW: the picture half way goes on screen, as the end of the main loop does (0x02004EFC-0x02004F24), without what
@ belongs to a step: keys, wireless, music, and the level's new tiles.
SHOW:
    push  {r4, lr}
    ldr   r4, =DATA
    ldr   r12, =0x01FF9010        @ the rest of the geometry commands
    blx   r12
    ldr   r0, =0x02085A74         @ swap
    ldr   r1, [r0, #4]
    ldr   r0, [r0]
    orr   r0, r0, r1, lsl #1
    ldr   r1, =0x04000540
    str   r0, [r1]
    bl    TABLES
    bl    WAITVB
    mov   r0, #1                  @ (for the checks: the picture in between is on screen)
    str   r0, [r4, #SHOWN]
    bl    TABLEBACK
    bl    WIPE
    bl    BGHALF
    bl    LOWHALF
    ldr   r12, =0x0200DA60        @ sprites to the screen
    blx   r12
    ldr   r12, =0x02006FAC        @ no sprites yet
    blx   r12
    ldr   r12, =0x02007278        @ start of the 3D picture, as in 0x02006FB8
    blx   r12
    ldr   r0, =0x04000440
    mov   r1, #3
    str   r1, [r0]
    mov   r1, #0
    str   r1, [r0, #0x14]
    mov   r1, #2
    str   r1, [r0]
    ldr   r0, [r4, #SHAPE]        @ a wipe with a shape: the real one
    cmp   r0, #0
    movne r0, #0
    blne  SHAPED
    pop   {r4, pc}

@ Fades and wipes: the game's object at 0x02088F48, for each screen: how open it is (+0x5AC, 0 to 0x1000), how much of it
@ a step adds (+0x5B4), state (+0x5BE, 0: none; 1 and 8: moving), kind (+0x5C0; +0x5C2 for both: 0 light, 1 windows, 2 a
@ shape in 3D). [0x0208547C]: the screen that has the 3D. The light has 16 levels and a fade takes 32 steps: nothing between.
.equ FADE, 0x02088F48

@ WIPE: windows half way: from what is on screen, half of what the next step adds.
WIPE:
    push  {r4-r7, lr}
    ldr   r4, =FADE
    ldrb  r0, [r4, #0x5C2]
    cmp   r0, #1
    popne {r4-r7, pc}
    ldr   r1, =0x0208547C
    ldr   r1, [r1]
    add   r5, r4, #0x5A0
    add   r2, r5, r1
    ldrb  r0, [r2, #0x1E]
    tst   r0, #9
    popeq {r4-r7, pc}
    add   r5, r5, r1, lsl #2
    ldr   r6, [r5, #0xC]
    ldr   r0, [r5, #0x14]
    add   r0, r6, r0, asr #1
    cmp   r0, #0x1000
    movgt r0, #0x1000
    bic   r0, r0, r0, asr #31
    str   r0, [r5, #0xC]
    mov   r0, r4
    ldr   r12, =0x020076AC
    blx   r12
    str   r6, [r5, #0xC]
    pop   {r4-r7, pc}

@ SHAPE3D: site 0x02008324, was `bl 0x02013BA8`: draws the shape: r0 the fade, r1 which, r2 its size (3 words), r3 0; the
@ stack: its light and its polygons' number. At 120 Hz it is for the picture half way; SHOW draws the real one.
SHAPE3D:
    push  {r4, lr}
    ldr   r4, =DATA
    ldr   r12, [r4, #HZ]
    cmp   r12, #0
    popeq {r4, lr}
    ldreq pc, =0x02013BA8
    mov   r0, #1
    bl    SHAPED
    pop   {r4, pc}
@ SHAPED: r0 1: half way; 0: as it is. r4 DATA.
@ It is a model: with MODE 0 it goes where it is told, and is not one of those drawn before their time (EARLY).
SHAPED:
    ldr   r1, [r4, #MODE]
    ldr   r2, [r4, #EARLY]
    push  {r1, r2, r4-r7, lr}
    mov   r1, #0
    str   r1, [r4, #MODE]
    sub   sp, sp, #20
    str   r0, [r4, #SHAPE]
    ldr   r6, =FADE
    ldr   r1, =0x0208547C
    ldr   r1, [r1]
    add   r5, r6, #0x5A0
    add   r7, r5, r1
    add   r5, r5, r1, lsl #2
    ldr   r2, [r5, #0xC]
    cmp   r0, #0
    streq r2, [r4, #SHAPEAT]      @ how open the last real one was
    cmpne r2, #0                  @ (a wipe that starts: that one was of another)
    ldrne r1, [r4, #SHAPEAT]
    subne r1, r2, r1
    addne r3, r1, #0x200
    cmpne r3, #0x400              @ (more: of another wipe)
    sublo r2, r2, r1, asr #1
    ldrb  r1, [r7, #0x20]
    mov   r0, #31
    cmp   r1, #8                  @ as 0x02008290 does
    movhs r3, #0x1000
    movhs r12, r2
    bhs   1f
    rsb   r3, r2, #0x1000
    add   r3, r3, r3, lsl #1
    movs  r3, r3, lsl #7
    cmp   r3, #0x1000
    movlt r3, #0x1000
    mov   r12, r3
    cmp   r1, #0
    beq   1f
    cmp   r2, #0x400
    movlt r0, r2, asr #5
1:  str   r3, [sp, #8]
    str   r3, [sp, #12]
    str   r12, [sp, #16]
    ldr   r3, [r6, #0x5A8]
    stmia sp, {r0, r3}
    mov   r0, r6
    add   r2, sp, #8
    mov   r3, #0
    ldr   r12, =0x02013BA8
    blx   r12
    add   sp, sp, #20
    pop   {r1, r2, r4-r7, lr}
    str   r1, [r4, #MODE]
    str   r2, [r4, #EARLY]
    bx    lr

@ LATER: site 0x02004F18 (ARM bl), was `bl 0x02010094`: right after the VBlank that ends a step the main loop reads
@ the buttons. WideMelon 120 renews them when it starts a picture, at line 0, 71 lines later; and the logic and the
@ picture in between take less than half of what is left up to the next VBlank. So the rest of the loop's end is done
@ first (sound, and what goes to the screen in the VBlank), and the buttons are read at LATELINE (at line 0 they may
@ still be the old ones). The picture is shown at the same time as without waiting, from buttons 8.4 ms newer.
@ X and Y come from the ARM7, which looks at them every 4 ms: they are as new as its last look.
@ Only if the last step had its picture in between, and what steps take (USED) leaves room for it.
@ START: 1 when the last step had it; then, the clock at the start of this one. WAITED: this step has waited.
LATER:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r6, =0x027FFC3C
    mov   r5, #0
    str   r5, [r4, #SHOWN]
    ldr   r0, [r4, #START]
    cmp   r0, #1
    ldreq r0, =FADE + 0x500       @ a fade changes what is on screen before the step: it has to be in the VBlank
    ldrheq r0, [r0, #0xBE]
    cmpeq r0, #0
    bne   1f
    ldr   r0, [r4, #USED]
    cmp   r0, #ROOM
    movle r5, #1
1:  str   r5, [r4, #WAITED]
    cmp   r5, #0
    bne   2f
    bl    CLOCK
    str   r0, [r4, #START]
    pop   {r4-r8, lr}
    ldr   pc, =0x02010094
2:  ldr   r12, =0x02014A30        @ the three calls that follow this one
    blx   r12
    ldr   r12, =0x02006F6C
    blx   r12
    ldr   r12, =0x020123D8
    blx   r12
    ldr   r5, =0x04000006         @ line of the screen
    ldr   r7, =0x04000210         @ interrupts wanted, and pending
    mrs   r8, cpsr
    orr   r0, r8, #0x80
    msr   cpsr_c, r0              @ held between the question and the halt, which they end all the same
    ldrh  r2, [r5, #-2]
    ldr   r1, =0x0028 + (LATELINE << 8)   @ one at that line too, besides the VBlank's
    strh  r1, [r5, #-2]
    mov   r1, #4
    str   r1, [r7, #4]
    ldr   r3, [r7]
    orr   r1, r3, #4
    str   r1, [r7]
3:  ldrh  r1, [r5]
    sub   r1, r1, #LATELINE
    cmp   r1, #192 - LATELINE     @ from that line to 191 (those before go below 0)
    blo   4f
    mov   r1, #0
    mcr   p15, 0, r1, c7, c0, 4
    ldrh  r1, [r5]
    sub   r1, r1, #LATELINE
    cmp   r1, #192 - LATELINE     @ from that line to 191 (those before go below 0)
    blo   4f
    str   r3, [r7]                @ another one: it is served (and may change what is wanted)
    msr   cpsr_c, r8
    nop
    msr   cpsr_c, r0
    ldr   r3, [r7]
    orr   r1, r3, #4
    str   r1, [r7]
    b     3b
4:  str   r3, [r7]
    strh  r2, [r5, #-2]
    mov   r1, #4
    str   r1, [r7, #4]
    msr   cpsr_c, r8
    bl    CLOCK
    str   r0, [r4, #START]
    pop   {r4-r8, lr}
    add   lr, lr, #12             @ what was after this call is done
    ldr   pc, =0x02010094
    .ltorg
