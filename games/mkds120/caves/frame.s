@ The picture in between. The game's logic keeps its 60 steps a second; at 120 Hz a step lasts two VBlanks:
@
@   VBlank S                 S+1                      S+2
@   | logic, draw 1/2 way    | draw the real state    |
@   |                        | shows: 1/2 way         | shows: the real state (when the original shows it)
@
@ RENDER: site 0x0203A378 (ARM bl), was `bl 0x02062284` (race_render), which it calls once or twice.
@ - Register 0x04FFFA80 (WideMelon 120) reads 2 where 120 Hz can be had. Anywhere else this only jumps to
@   race_render, so the game is the original.
@ - Stays at 60 Hz: wireless and Wi-Fi races (one exchange per VBlank), and cameras that draw 3D on both
@   screens (the game changes screen every step).
@ - SV is the VBlank a step starts at. If the logic alone ended after S+1, there is no time for the picture in
@   between: it is skipped and the real one is shown on time.
@ - The loop's own wait (0x02037658) shows no picture and does not wait when a VBlank passed since the last
@   one: bit 0 of its flags is set again after the VBlank in the middle.
RENDER:
    push  {r4-r11, lr}
    ldr   r4, =DATA
    mov   r0, #1
    str   r0, [r4, #RACING]
    ldr   r0, [r4, #STEP]
    add   r10, r0, #1
    str   r10, [r4, #STEP]
    ldr   r0, [r4, #REC]          @ first turn after a menu: its 3D is not written down (menu.s)
    cmp   r0, #0
    ldrne r12, =RECSTOP
    blxne r12
    ldr   r5, =0x04FFFA80
    ldr   r0, [r5]
    cmp   r0, #2
    bne   plain
    ldr   r0, =0x0217A9E0         @ wireless
    ldr   r0, [r0]
    cmp   r0, #0
    ldrne r0, [r0]
    cmpne r0, #0
    bne   plain
    ldr   r0, =0x021759A0         @ race configuration
    ldr   r0, [r0]
    ldr   r1, [r0, #8]            @ mode: 5 = Wi-Fi
    cmp   r1, #5
    beq   plain
    bl    TWOCAM
    ldr   r7, =0x027FFC3C         @ VBlanks since power-on
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    bne   1f
    mov   r0, #1                  @ first step: the display changes at the next VBlank
    str   r0, [r4, #HZ]
    mov   r0, #2
    str   r0, [r5]
    ldr   r0, [r7]
    add   r0, r0, #1
    str   r0, [r4, #SV]
    b     full
1:  ldr   r6, [r4, #SV]
    ldr   r0, [r7]
    subs  r1, r0, r6              @ VBlanks since the step started
    movmi r6, r0
    cmp   r1, #6
    movhs r6, r0
    add   r2, r6, #2
    str   r2, [r4, #SV]
    sub   r1, r0, r6
    cmp   r1, #1
    bhi   full                    @ more than a step late: the loop skips a picture by itself
    beq   late
    mov   r9, #1
    bl    WALK
    bl    SIDE
    bl    SIGN
    bl    SAVE
    ldr   r12, =0x02062284
    blx   r12
    bl    UNDO
    bl    SIGNBACK
    mov   r9, #2
    bl    WALK
    ldr   r0, [r7]
    sub   r0, r0, r6
    cmp   r0, #1
    bhs   setbit                  @ too long: this picture takes the place of the real one
    ldr   r0, =0x02175580         @ swap, as in 0x02037658
    ldr   r1, [r0]
    ldrh  r0, [r1, #0xA]
    cmp   r0, #1
    bne   setbit
    ldr   r1, [r1, #0x6C]
    ldrb  r2, [r1, #3]
    ldrb  r1, [r1, #2]
    orr   r1, r1, r2, lsl #1
    ldr   r0, =0x04000540
    str   r1, [r0]
    ldr   r12, =0x020AE824        @ sprites of the race, and those of the pause (Thumb): the loop does it after RENDER
    blx   r12
    ldr   r12, =0x020B255D
    blx   r12
    mov   r0, #1
    str   r0, [r4, #HUDDONE]
    ldr   r0, [r7]
    cmp   r0, r6
    bne   1f                      @ the VBlank came meanwhile
    mov   r0, #1
    mov   r1, #1
    ldr   r12, =0x0200C894        @ wait for the VBlank
    blx   r12
1:  bl    SCREENS
    bl    GATE
    ldreq r12, =RACE2D
    blxeq r12
    ldr   r12, =0x0214A9D0        @ G3X_Reset, as at the start of a step
    blx   r12
    bl    SETBIT
    b     last
late:
    bl    SETBIT
full:
    mov   r9, #0
    bl    WALK
last:
    bl    SIDE
    ldr   r12, =0x02062284
    blx   r12
    bl    SIDEBACK
    b     out
setbit:
    bl    SETBIT
out:
    ldr   r0, [r4, #OLDCAM]
    cmp   r0, #0
    blne  SETCAM
    pop   {r4-r11, pc}
plain:
    ldr   r0, [r4, #HZ]
    cmp   r0, #0
    movne r0, #0
    strne r0, [r4, #HZ]
    movne r0, #1
    strne r0, [r5]
    pop   {r4-r11, lr}
    ldr   pc, =0x02062284

@ Two screens with one 3D engine (the fly-over before a race): the game draws the upper view in one step and the lower
@ one in the next, 30 a second each; the other screen shows a copy. At 120 both are drawn in every step. The views have
@ the same camera and differ in the window's top and bottom (+0x78, +0x7C: one is the other's complement).
@ TWOCAM: the upper view's camera (+0x24C = 1) stands for both; the lower one's is copied to it.
TWOCAM:
    push  {r4, lr}
    mov   r1, #0
    str   r1, [r4, #OLDCAM]
    ldr   r0, =0x0217AA4C         @ current camera
    ldr   r0, [r0]
    ldr   r1, [r0, #CAMMODE]
    str   r1, [r4, #TWO]
    cmp   r1, #2
    popne {r4, pc}
    str   r0, [r4, #OLDCAM]
    mov   r3, r0
    ldr   r0, =UPCAM
    ldr   r0, [r0]
    mov   r1, #0
1:  cmp   r1, #0x60               @ all but the lens (+0x60 to +0x8C)
    moveq r1, #0x90
    ldr   r2, [r3, r1]
    str   r2, [r0, r1]
    add   r1, r1, #4
    cmp   r1, #0xA8
    bne   1b
    ldr   r1, [r3, #0x78]
    ldr   r2, [r3, #0x7C]
    mvn   r1, r1
    mvn   r2, r2
    str   r2, [r0, #0x78]
    str   r1, [r0, #0x7C]
    bl    SETCAM
    pop   {r4, pc}
SETCAM:                            @ r0 becomes the current camera
    ldr   r1, =0x0217AA4C
    str   r0, [r1]
    add   r0, r0, #0x30
    str   r0, [r1, #0x10]
    bx    lr

@ SIDE: before a picture is drawn: the view of the screen that will show it (bit 0 of the flags, turned over by
@ 0x02055E54 at every picture). SIDEBACK: the upper one again.
SIDE:
    mov   r0, #0
    str   r0, [r4, #SIDED]
    ldr   r0, [r4, #TWO]
    cmp   r0, #0
    bxeq  lr
    ldr   r0, =0x0217A9E4
    ldr   r0, [r0]
    ldrh  r0, [r0, #8]
    tst   r0, #1
    bxne  lr
    mov   r0, #1
    str   r0, [r4, #SIDED]
flip:
    ldr   r0, =0x0217AA4C
    ldr   r0, [r0]
    ldr   r1, [r0, #0x78]
    ldr   r2, [r0, #0x7C]
    mvn   r1, r1
    mvn   r2, r2
    str   r2, [r0, #0x78]
    str   r1, [r0, #0x7C]
    bx    lr
SIDEBACK:
    ldr   r0, [r4, #SIDED]
    cmp   r0, #0
    bne   flip
    bx    lr

@ SIGN: the big signs (3, 2, 1, GO, GOAL) are a model with an animation of whole frames. The library can also work
@ out the poses between two frames, when its flag says so. SIGNBACK: as it was.
SIGN:
    mov   r3, #0
    str   r3, [r4, #SIGNED]
    ldr   r0, =0x021759A0
    ldr   r0, [r0]
    ldr   r0, [r0, #0xC]
    cmp   r0, #0
    bxne  lr
    ldr   r0, =0x0217B014
    ldr   r0, [r0]
    cmp   r0, #0
    bxeq  lr
    ldr   r0, [r0, #0x20]         @ list of models: the first one. There is none between two signs
    cmp   r0, #0
    bxeq  lr
    ldrh  r1, [r0, #0x10]
    cmp   r1, #0
    bxeq  lr
    ldr   r0, [r0]
    cmp   r0, #0
    bxeq  lr
    ldr   r0, [r0, #0x10]         @ animation of the joints: frame (20.12), ratio, data
    cmp   r0, #0
    bxeq  lr
    ldr   r1, [r0]
    ldr   r2, [r4, #SIGNF]
    str   r1, [r4, #SIGNF]
    sub   r2, r1, r2
    cmp   r2, #0x1000
    bxne  lr
    str   r0, [r4, #SIGNED]
    sub   r1, r1, #0x800
    str   r1, [r0]
    ldr   r0, [r0, #8]
    ldr   r1, [r0, #8]
    str   r1, [r4, #SIGNFL]
    orr   r1, r1, #1
    str   r1, [r0, #8]
    bx    lr
SIGNBACK:
    ldr   r0, [r4, #SIGNED]
    cmp   r0, #0
    bxeq  lr
    ldr   r1, [r4, #SIGNF]
    str   r1, [r0]
    ldr   r0, [r0, #8]
    ldr   r1, [r4, #SIGNFL]
    str   r1, [r0, #8]
    bx    lr

@ SCREENS: at the VBlank in the middle of a step, what the loop's VBlank work does to change the screens over.
SCREENS:
    push  {r3, lr}
    ldr   r0, [r4, #TWO]
    cmp   r0, #0
    beq   1f
    ldr   r0, =0x0217A9E4
    ldr   r0, [r0]
    ldr   r0, [r0]
    cmp   r0, #1
    ldreq r12, =0x02055E54
    blxeq r12
    ldr   r0, =0x021759A0
    ldr   r0, [r0]
    ldr   r0, [r0, #0xC]
    cmp   r0, #3
    ldreq r12, =0x020C4E48
    blxeq r12
1:  pop   {r3, pc}

SETBIT:
    ldr   r0, =0x02175580
    ldr   r0, [r0]
    ldrb  r1, [r0, #0xD8]
    orr   r1, r1, #1
    strb  r1, [r0, #0xD8]
    bx    lr

@ START: site 0x02037A40 (ARM b), was `push {r4, lr}`: the start of every turn of every scene's loop. A turn
@ without RENDER is not a race: nothing kept from before is used (STEP jumps). Its rate is menu.s's business.
START:
    ldr   r0, =DATA
    ldr   r1, [r0, #RACING]
    cmp   r1, #0
    mov   r1, #0
    str   r1, [r0, #RACING]
    bne   1f
    ldr   r2, [r0, #STEP]
    add   r2, r2, #2
    str   r2, [r0, #STEP]
1:  push  {r4, lr}
    ldr   pc, =0x02037A44

@ CALLB: the function the scene loop calls at four points of a turn (pointer 0x02175584), r0 = which. menu.s is in
@ memory that overlay 2 (download play) also uses: only with overlay 1 there and menu.s whole.
CALLB:
    push  {r3, lr}
    bl    GATE
    pop   {r3, lr}
    bxne  lr
    ldr   pc, =MENU
GATE:                              @ eq: menu.s can be used. Changes r1, r2
    ldr   r1, =0x021804C0
    ldr   r1, [r1]
    ldr   r2, =0xB089B530
    cmp   r1, r2
    ldreq r1, =MENUEND
    ldreq r1, [r1]
    ldreq r2, =MAGIC
    cmpeq r1, r2
    bx    lr

@ HUD1, HUD2: sites 0x0203A37C and 0x0203A380 (ARM bl), the race's sprites after RENDER. Not twice in a step.
HUD1:
    ldr   r0, =DATA
    ldr   r0, [r0, #HUDDONE]
    cmp   r0, #0
    bxne  lr
    ldr   pc, =0x020AE824
HUD2:
    ldr   r0, =DATA
    ldr   r1, [r0, #HUDDONE]
    cmp   r1, #0
    movne r1, #0
    strne r1, [r0, #HUDDONE]
    bxne  lr
    ldr   r12, =0x020B255D
    bx    r12
    .ltorg
