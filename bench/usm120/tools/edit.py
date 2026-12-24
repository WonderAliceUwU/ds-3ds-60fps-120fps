p='games/usm/caves/data.s'; s=open(p).read()
s=s.replace('''.equ NODES_A,  DATA + 0xC0''','''.equ SENT,     DATA + 0x3C      @ 1: the lists as they are now have been sent whole
.equ IN_STEP,  DATA + 0x40      @ 1: inside STEP
.equ COST,     DATA + 0x44      @ scanlines that the halfway picture takes, the worst of late
.equ USED,     DATA + 0x48      @ scanlines from the buttons to the halfway picture done, the worst of late
.equ T0,       DATA + 0x4C      @ scanlines left when the buttons were read
.equ NODES_A,  DATA + 0xC0''')
s=s.replace('''.equ VCOUNTER, ''','''.equ VCOUNT,      0x04000006
.equ SWAP_REG,    0x04000540
.equ VCOUNTER, ''')
s=s.replace(".equ SWAP_3D,     0x0207D890\n","")
s=s.replace('''@ An in-between value''','''.equ LINES,    263              @ scanlines of a refresh, the VBlank starts at 192
.equ MARGIN,   10               @ lines kept free: the geometry engine ends after the sending does

@ An in-between value''')
open(p,'w').write(s)
p='games/usm/caves/frame.s'; s=open(p).read()
a=s.index('@ One pass'); b=s.index('    push  {r4-r8, lr}')
s='''@ One pass of the main loop, at 120 Hz with two pictures.
@
@ The game runs 60 fixed steps a second, 1 VBlank each. It keeps them. While the display refreshes at 120 Hz a step
@ has two VBlanks. STEP sends the 3D of step k-1, runs the logic of step k and fills the draw lists. Here:
@   first:  STEP without its sending, k-1 is on the screen already. In its end, just before the swap, the lists of step
@           k are sent with everything halfway between k-1 and k (blend.s), then it is all put back
@   second: the lists of step k are sent as they are
@ so the screen shows k-1, k-1/2, k, k+1/2... and a button is seen one refresh after the step that read it, where the
@ original takes two. Nothing the logic reads changes: it is the original game's, step by step.
@ No time for the halfway picture before the first VBlank: only the whole one, still by the second.
@
@ Site 0x02000D24 (main loop): `bl STEP`. r0 is its argument.
frame:
'''+s[b:]
s=s.replace('''1:  mov   r0, r8
    ldr   r12, =STEP
    blx   r12
''','''1:  bl    lines_left
    str   r0, [r4, #T0 - DATA]
    mov   r0, #1
    str   r0, [r4, #IN_STEP - DATA]
    mov   r0, r8
    ldr   r12, =STEP
    blx   r12
    mov   r0, #0
    str   r0, [r4, #IN_STEP - DATA]
''')
a=s.index('1:  str   r0, [r7]\n'); b=s.index('back_to_60:')
s=s[:a]+'''1:  str   r0, [r7]
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #0
    bne   2f                    @ this step is whole on the screen already
    ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
    subs  r0, r0, r1
    bpl   keep                  @ the step took its two VBlanks: no time for another picture

    mov   r0, #1
    bl    sprites               @ halfway sprites, as the picture on screen now
    bl    send_whole
    bl    swap
    ldr   r12, =VBLANK_SYNC
    blx   r12
    mov   r0, #0
    bl    sprites
    pop   {r4-r8, lr}
    bx    lr

2:  ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
    subs  r0, r0, r1
    bpl   keep
    ldr   r12, =VBLANK_SYNC
    blx   r12
    b     2b
keep:
    bl    sprites_keep
    pop   {r4-r8, lr}
    bx    lr

'''+s[b:]
s=s.replace('''    str   r0, [r4, #SHAD_N - DATA]
    bl    sprites_keep''','''    str   r0, [r4, #SHAD_N - DATA]
    str   r0, [r4, #SENT - DATA]
    bl    sprites_keep''')
s=s.replace('''@ First call: the area''','''@ Site 0x020833E4 (START_SEND, first instruction): at the start of STEP. Nothing to send when it is on the screen.
start_send:
    ldr   r12, =DATA
    ldr   r1, [r12, #MODE - DATA]
    cmp   r1, #2
    ldreq r1, [r12, #SENT - DATA]
    cmpeq r1, #1
    bxeq  lr
    push  {lr}
    ldr   r12, =START_SEND + 4
    bx    r12

@ Site 0x0207D890 (first instruction): the swap of the 3D buffers at the end of STEP.
step_swap:
    push  {r4-r8, lr}
    ldr   r4, =DATA
    ldr   r0, [r4, #MODE - DATA]
    cmp   r0, #2
    ldreq r0, [r4, #IN_STEP - DATA]
    cmpeq r0, #1
    ldreq r0, [r4, #SENT - DATA]
    cmpeq r0, #1
    bne   3f                    @ STEP has sent something itself
    bl    blend_all
    bl    lines_left
    mov   r5, r0
    ldr   r1, [r4, #COST - DATA]
    add   r1, r1, #MARGIN
    cmp   r0, r1
    movgt r7, #0                @ time for the halfway picture
    movle r7, #1
    blle  restore_all           @ none: the whole one now
    bl    send_whole
    str   r7, [r4, #SENT - DATA]
    cmp   r7, #0
    bleq  restore_all
    bl    lines_left
    sub   r1, r5, r0
    ldr   r2, [r4, #COST - DATA]
    sub   r2, r2, #1
    cmp   r1, r2
    movlt r1, r2
    str   r1, [r4, #COST - DATA]
3:  bl    swap
    pop   {r4-r8, lr}
    bx    lr

swap:
    ldr   r0, =SWAP_REG
    mov   r1, #3
    str   r1, [r0]
    bx    lr

@ Sends the lists as they are in memory now.
@ A cartridge read and the 3D sending cannot overlap (the SDK stops the machine): the game holds its reads while it
@ sends, and so does this. The reads left for the step stay the same.
send_whole:
    push  {r4-r6, lr}
    ldr   r4, =DATA
    mov   r0, #0
    str   r0, [r4, #SENT - DATA]
    ldr   r12, =RESET_3D
    blx   r12
    ldr   r6, =STREAM
    ldr   r6, [r6]
    mov   r0, r6
    ldr   r12, =STREAM_STOP
    blx   r12
    ldr   r0, =RENDER
    ldr   r0, [r0]
    ldr   r12, =START_SEND      @ waits (send_wait)
    blx   r12
    mov   r0, r6
    ldrb  r1, [r6, #0x53]
    mov   r2, #1
    strb  r2, [r6, #0x53]
    ldr   r12, =STREAM_GO
    blx   r12
    mov   r0, #1
    str   r0, [r4, #SENT - DATA]
    pop   {r4-r6, lr}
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
    subs  r0, r0, #192
    addmi r0, r0, #LINES
    ldr   r12, =DUE
    ldr   r12, [r12]
    sub   r12, r12, #1
    sub   r2, r12, r2
    mov   r12, #LINES & 0xFF
    orr   r12, r12, #LINES & 0xF00
    mul   r3, r2, r12
    sub   r0, r3, r0
    bx    lr

@ First call: the area''')
open(p,'w').write(s)
p='games/usm/notes/build_codes.py'; s=open(p).read()
s=s.replace('''    (0x02085B34,''','''    (0x020833E4, "start_send", "stmdb sp!, {lr}", "3D lists: not sent again when they are on the screen"),
    (0x0207D890, "step_swap", "ldr r0, [pc, #8]", "end of the step: the halfway picture"),
    (0x02085B34,''',1)
open(p,'w').write(s)
