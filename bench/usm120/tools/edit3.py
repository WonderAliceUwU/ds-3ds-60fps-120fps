p='games/usm/caves/frame.s'; s=open(p).read()
s=s.replace('''    str   r1, [r4, #COST - DATA]
3:  bl    swap''','''    str   r1, [r4, #COST - DATA]
    ldr   r1, [r4, #T0 - DATA]
    sub   r0, r1, r0
    str   r0, [r4, #USED - DATA]
3:  bl    swap''')
open(p,'w').write(s)
