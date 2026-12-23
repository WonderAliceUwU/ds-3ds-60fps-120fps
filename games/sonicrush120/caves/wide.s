@ The acts in widescreen: more level at both sides of the screens that have room for it, not a stretched picture. An extra
@ apart from the 120 codes, which works with them or without them. See "Widescreen" in GAME.md.
@
@ WideMelon draws the sides if the game asks for it (0x04FFFA84: reads how many pixels more there are at each
@ side | the screens with room for them << 8 (1 top, 2 bottom) | 0x400, or 0 if it can't draw them; what is written: the pixels
@ | how far the ground's map begins to the left << 8 | rows of the background's map with a picture that ends at the
@ sides, to be shown reflected there << 16 | the screens << 24). The screens can change in any step.
@ The game does the rest: the ground's map begins BEFORE pixels to the left and more of it is copied, sprites are
@ drawn up to the new edges, and the marker goes to the left one on a screen that is wide. The camera, and with it the
@ logic, is untouched.
@
@ WDATA: +0 how far to the left the map begins, or 0; +4 the map in VRAM was made that way, or 0; +8 what the register
@ read, or 0 out of the acts; +12 the pixels | the screens << 8 while the sides are being drawn, else 0.

.equ MARKER, 0x02335E00            @ the stages' code that draws the marker, up to 0x02337000
.equ BEFORE, 48                    @ the 43 of 16:9, in whole tiles

@ W_STEP: site 0x02000BE4, was `bl 0x02034114` (in each step, after the logic and before the picture).
W_STEP:
    push  {r4, lr}
    ldr   r12, =0x02034114
    blx   r12
    ldr   r4, =WDATA
    ldr   r3, =0x04FFFA84
    ldr   r2, [r3]
    and   r0, r2, #0xFF
    cmp   r0, #BEFORE
    bichi r2, r2, #0x300
    ldr   r0, =0x022C5C80          @ first word of the stages' overlay
    ldr   r0, [r0]
    ldr   r1, =0xE92D4010
    cmp   r0, r1
    movne r2, #0
    tst   r2, #0x300
    movne r1, #BEFORE
    bne   1f
    tst   r2, #0x400               @ no screen has room: if the map is already made for it, it stays so until the act ends
    ldrne r1, [r4]                 @ (making it again would show), and the pictures are the same
    moveq r1, #0
1:
    str   r1, [r4]
    str   r2, [r4, #8]
    ldr   r0, [r4, #4]
    cmp   r1, #0
    moveq r0, #0
    ldr   r12, =0x0236AAD8         @ are both grounds on screen? Not while the act presents itself
    ldr   r1, [r12]
    ldr   r12, [r12, #0x64]
    tst   r1, #3
    tstne r12, #3
    moveq r0, #0
    str   r0, [r4, #4]             @ (it stays through a pause, when the map is not made again)
    cmp   r0, #0
    moveq r2, #0
    ands  r0, r2, #0x300
    andne r1, r2, #0xFF
    orrne r1, r1, r0
    moveq r1, #0
    str   r1, [r4, #12]            @ for the marker: bosses and the title card have no sides
    and   r1, r1, #0xFF
    orr   r1, r1, r0, lsl #16
    cmp   r2, #0
    beq   2f
    orr   r1, r1, #BEFORE << 8
    ldr   r0, =0x022C449E          @ the zone's number, in the name of its sound file ("/snd/z1s/...")
    ldrb  r0, [r0]
    cmp   r0, #'2'                 @ these have a sky of 256 pixels that never moves, in the first rows
    orreq r1, r1, #216 << 16
    cmp   r0, #'7'
    orreq r1, r1, #184 << 16
2:
    str   r1, [r3]
    pop   {r4, pc}

@ W_FROM1, W_FROM2: sites 0x0233B6D4 and 0x0233B8C0, were `ldrsh r1, [r0, #0x18]` and `ldrsh r0, [r7, #0x18]`: what is
@ added to the camera's x to know where the ground's map begins (when it is made, and when it is copied).
W_FROM1:
    ldrsh r1, [r0, #0x18]
    ldr   r3, =WDATA
    ldr   r2, [r3]
    sub   r1, r1, r2
    str   r2, [r3, #4]
    bx    lr
W_FROM2:
    ldrsh r0, [r7, #0x18]
    ldr   r2, =WDATA
    ldr   r2, [r2]
    sub   r0, r0, r2
    bx    lr

@ W_COLS1, W_COLS2: sites 0x0233B904 and 0x0233B998, were `ldrsh r1, [r7, #0x1e]` and `ldrsh r0, [r7, #0x1e]`: how many
@ pixels of the map are copied.
W_COLS1:
    ldrsh r1, [r7, #0x1e]
    ldr   r2, =WDATA
    ldr   r2, [r2]
    add   r1, r1, r2, lsl #1
    bx    lr
W_COLS2:
    ldrsh r0, [r7, #0x1e]
    ldr   r3, =WDATA
    ldr   r3, [r3]
    add   r0, r0, r3, lsl #1
    bx    lr

@ W_BLOCK: site 0x0233B7E8, was `ldrh r0, [r0, #4]` (the block of 64 x 64 pixels to put in the map; r0 = its place in the
@ level's list - 4). fp + sb = its column. Past the ends of the level, where the camera never went, the block at the end
@ is repeated.
W_BLOCK:
    add   r1, fp, sb
    ldr   r3, [sp, #0x30]          @ how many the level has
    cmp   r1, #0
    sublt r0, r0, r1, lsl #1
    subs  r1, r1, r3
    addge r1, r1, #1
    subge r0, r0, r1, lsl #1
    ldrh  r0, [r0, #4]
    bx    lr

@ W_HUDX1: site 0x02032CDC, was `strh r2, [r0, #4]`, and W_HUDX2: site 0x02032428, the same (x of a sprite of the kind that
@ is drawn by both engines; r6 and r5 = which one). Those that the marker's code draws go to the left edge of a wide screen.
W_HUDX1:
    push  {r3, lr}
    ldr   r12, [sp, #8+0x54+16]    @ who asked for it
    ldr   r3, =MARKER
    sub   r12, r12, r3
    cmp   r12, #0x1200
    bcs   1f
    mov   r3, r6
    bl    W_LEFT
    sub   r2, r2, r3
1:
    strh  r2, [r0, #4]
    pop   {r3, pc}
W_HUDX2:                           @ (lr is in use here: a jump there and back)
    ldr   r3, [sp, #0x54+32]
    ldr   sl, =MARKER
    sub   r3, r3, sl
    cmp   r3, #0x1200
    bcs   1f
    push  {lr}
    mov   r3, r5
    bl    W_LEFT
    pop   {lr}
    sub   r2, r2, r3
1:
    strh  r2, [r0, #4]
    b     0x0203242C

@ W_LEFT: r3 = engine -> how far to the left its marker goes: 0 if the screen that will show its picture is not wide. When the screens are about to change places (0x200 in the camera's flags) the picture being made is for after the
@ change, and 0x400 says how it will be (the game's own 0x02338728); else they stay as the hardware has them.
W_LEFT:
    push  {r0, r1, lr}
    ldr   r0, =WDATA
    ldr   r0, [r0, #12]
    ldr   r1, =0x0236AAD8
    ldr   r1, [r1, #0xC8]
    tst   r1, #0x200
    bne   1f
    ldr   r1, =0x04000304
    ldrh  r1, [r1]
    mvn   r1, r1, lsr #5           @ bit 15 (engine A on top) -> bit 10, the other way round
1:
    mov   r1, r1, lsr #10
    and   r1, r1, #1               @ the engine on top
    cmp   r1, r3
    moveq r1, #0x100
    movne r1, #0x200
    tst   r0, r1
    andne r3, r0, #0xFF
    moveq r3, #0
    pop   {r0, r1, pc}
