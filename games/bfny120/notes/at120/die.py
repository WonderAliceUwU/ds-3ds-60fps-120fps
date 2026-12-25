"""die.py codes state: the player's health at 1 until it dies, then the retry screen and back to play; original and codes, half a second each line"""
from cmpa import *
F,st=sys.argv[1:3]
for A in (0,1):
    n=1+A; m=M('bfny120',n,4,st,F if A else None); m.f(n=30*n); S=0x02172A98; P=[]; dead=0; line=[]
    for i in range(50):
        r=m.ram.view('<u4'); o,w=objs(r); h=next((x for x in o if w(w(x)+0x68)==0x02035A54),0)
        if h and not dead: m.w(0x02161324,1); m.w(h+0x210,1)
        a=m.r(S); m.f(KEY['A'] if dead>4 and i%3==0 else 0,None,n=8*n); m.f(n=22*n); dead+=not m.r(0x02161324) or dead>0
        line.append((m.r(S)-a,m.r(0x02161324)));
        if i%5==4: P.append(m.screens())
    print('codes   ' if A else 'original',' '.join('%d/%d'%x for x in line),'mode',m.r(0x023D9004) if A else '-',flush=True); wm.sheet(P,f'out/bfny120/die{A}.png',10,1)
