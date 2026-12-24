p='games/usm/caves/data.s'; s=open(p).read()
s=s.replace('''.equ T0,       DATA + 0x4C      @ scanlines left when the buttons were read
''','''.equ T0,       DATA + 0x4C      @ scanlines left when the buttons were read
.equ OLD_WAY,  DATA + 0x50      @ 1: no time for the halfway picture inside the step, it goes after the whole one
.equ MISSES,   DATA + 0x54      @ grows with every halfway picture left out, shrinks with the others
.equ QUIET,    DATA + 0x58      @ steps in a row, the old way, with time enough for the new one
.equ BLEND_T,  DATA + 0x5C      @ scanlines that blending takes
''')
s=s.replace('''@ An in-between value''','''.equ SPARE,    24               @ and this many more to read the buttons late, or to go back to the new way
.equ TO_LINE0, 71               @ lines from the VBlank to the start of the next refresh
.equ DISPSTAT, 0x04000004
.equ IE,       0x04000210

@ An in-between value''',1)
open(p,'w').write(s)
p='games/usm/caves/frame.s'; s=open(p).read()
s=s.replace('''@ No time for the halfway picture before the first VBlank: only the whole one, still by the second.
''','''@ No time for the halfway picture before the first VBlank: only the whole one, still by the second. When that happens
@ often (ARM9 at x1) the order changes to the other way: STEP sends k-1 itself, and the halfway picture of k goes in
@ the second VBlank. That needs less time in the first and shows buttons one refresh later.
''')
# second half of the frame
s=s.replace('''    bl    sprites               @ halfway sprites, as the picture on screen now
    bl    send_whole
    bl    swap
''','''    bl    sprites               @ halfway sprites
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
''')
s=s.replace('''    mov   r0, #0
    bl    sprites
    pop   {r4-r8, lr}
    bx    lr

2:  ldr''','''    mov   r0, #0
    bl    sprites
    bl    late_buttons
    pop   {r4-r8, lr}
    bx    lr

2:  ldr''')
s=s.replace("send_whole","send_lists")
a=s.index("    bne   3f\n    bl    blend_all             @ notes"); b=s.index("3:  bl    swap\n")
s=s[:a]+'''    bne   3f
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
    str   r1, [r4, #COST - DATA]
    ldr   r1, [r4, #T0 - DATA]
    sub   r1, r1, r0
    ldr   r2, [r4, #USED - DATA]
    sub   r2, r2, #1
    cmp   r1, r2
    movlt r1, r2
    str   r1, [r4, #USED - DATA]
'''+s[b:]
s=s.replace('''3:  bl    swap
    pop   {r4-r8, lr}
    bx    lr
''','''3:  bl    swap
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
    blt   9f                    @ it is not just after the VBlank
    ldr   r4, =VCOUNT
    ldr   r5, =IE
    mrs   r6, cpsr
    orr   r0, r6, #0x80
    msr   cpsr_c, r0
    mov   r1, #0x28             @ line 0, interrupt on, the VBlank one stays on
    strh  r1, [r4, #-2]
    ldr   r1, [r5]
    orr   r1, r1, #4
    str   r1, [r5]
1:  ldrh  r1, [r4]
    cmp   r1, #192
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
''',1)
open(p,'w').write(s)
p='games/usm/caves/data.s'; s=open(p).read()
s=s.replace(".equ DISPSTAT, 0x04000004\n",'''.equ LINES_LATE, 156            @ LINES - TO_LINE0 - MARGIN - SPARE = 158, a value that fits
.equ LINES_NOW, 272             @ up to 9 lines after the second VBlank
''')
open(p,'w').write(s)
