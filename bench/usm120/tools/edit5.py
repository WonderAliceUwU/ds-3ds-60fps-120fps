p='games/usm/caves/frame.s'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a
    s=s.replace(a,b,n)
r('''    ldreq r1, [r12, #SENT - DATA]
    cmpeq r1, #1
    bxeq  lr
''','''    bne   1f
    ldr   r1, [r12, #SENT - DATA]
    cmp   r1, #1
    ldreq r1, [r12, #OLD_WAY - DATA]
    cmpeq r1, #0
    bxeq  lr
1:''')
r('''    bpl   keep                  @ the step took its two VBlanks: no time for another picture
''','''    bpl   5f                    @ the step took its two VBlanks: no time for another picture
''')
r('''2:  ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
''','''5:  ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    bne   forget                @ this step has not been noted
    b     keep

2:  ldr   r0, [r5]
    ldr   r1, [r4, #DUE - DATA]
''')
r('''    str   r2, [r4, #QUIET - DATA]
    b     3b
''','''    str   r2, [r4, #QUIET - DATA]
    blge  blend_all             @ only to note the step
    ldr   r0, [r4, #OLD_WAY - DATA]
    cmp   r0, #0
    bleq  restore_all
    b     3b
''')
r('''    cmn   r0, #LINES_NOW
    blt   9f                    @ it is not just after the VBlank''','''    cmn   r0, #LINES_NOW
    blt   9f                    @ the refresh is about to start or has''')
open(p,'w').write(s)
p='games/usm/caves/data.s'; s=open(p).read()
r('''.equ LINES_NOW, 272             @ up to 9 lines after the second VBlank''','''.equ LINES_NOW, 320             @ up to 57 lines after the second VBlank''')
open(p,'w').write(s)
