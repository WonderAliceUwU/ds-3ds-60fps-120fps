p='games/usm/caves/data.s'; s=open(p).read()
s=s.replace(".equ RESET_3D,    0x0207D8A4",".equ RESET_3D,    0x02093148    @ what 0x0207D8A4 jumps to"); open(p,'w').write(s)
p='games/usm/caves/frame.s'; s=open(p).read()
s=s.replace('''@ Site 0x020833E4 (START''','''@ Site 0x0207D8A4 (first instruction): the reset of the 3D engine at the start of STEP. When STEP sends nothing the
@ matrices of the last picture have to stay: the logic measures the loading area with them.
start_reset:
    ldr   r12, =DATA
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

@ Site 0x020833E4 (START''',1); open(p,'w').write(s)
p='games/usm/notes/build_codes.py'; s=open(p).read()
s=s.replace('''    (0x020833E4,''','''    (0x0207D8A4, "start_reset", "ldr r12, [pc]", "3D engine: not reset when nothing is sent"),
    (0x020833E4,''',1); open(p,'w').write(s)
