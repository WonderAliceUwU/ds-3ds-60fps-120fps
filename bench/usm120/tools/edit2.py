p='games/usm/caves/frame.s'; s=open(p).read()
s=s.replace('''    subs  r0, r0, #192
    addmi r0, r0, #LINES
    ldr   r12, =DUE
    ldr   r12, [r12]
    sub   r12, r12, #1
    sub   r2, r12, r2
    mov   r12, #LINES & 0xFF
    orr   r12, r12, #LINES & 0xF00
    mul   r3, r2, r12
    sub   r0, r3, r0
''','''    ldr   r1, =LINES
    subs  r0, r0, #192
    addmi r0, r0, r1
    ldr   r3, =DUE
    ldr   r3, [r3]
    sub   r3, r3, #1
    sub   r2, r3, r2
    mul   r3, r2, r1
    sub   r0, r3, r0
''')
s=s.replace('''    ldreq r0, [r4, #SENT - DATA]
    cmpeq r0, #1
    bne   3f                    @ STEP has sent something itself
    bl    blend_all
''','''    bne   3f
    bl    blend_all             @ notes the step for the next one, too
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #1
    blne  restore_all           @ STEP has sent step k-1 itself
    ldr   r0, [r4, #SENT - DATA]
    cmp   r0, #1
    bne   3f
''')
open(p,'w').write(s)
