"""sprm.py state script n : the codes at 120: sprites of pictures in between against both neighbours, by key"""
from lib import *
import sys
H=0x023D4C10
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); m=M(0,4,None if st=='-' else st,C_); m.f(0,None,8)
F=[]
for i,(q,t) in enumerate(seq(sc,n)):
    t1=m.t+1/59.82610
    while m.t<t1-1e-4:
        m.f(q,t); F.append((i,m.now,m.r(H+16),m.r(H+20),m.scr(),m.oam.view('<u2').reshape(2,128,4).copy(),m.r(S_),m.r(0x02134C74)&255))
hz=sum(f[1]==2 for f in F); print(st,sc[:40],'pictures',len(F),'at 120',hz,'halves',F[-1][2]-F[0][2],'steps',F[-1][3]-F[0][3])
nw=[sum((F[i][4][e]!=F[i-1][4][e]).any() for i in range(1,len(F))) for e in(0,1)]; print(' new pictures up/low',nw)
# picture i is the half: neighbours i-1 (real), i+1 (real)
fl=[]
for i in range(2,len(F)-3):
    if F[i][2]==F[i-1][2]: continue
    a,b,c=F[i][4],F[i+1][4],F[i+2][4]      # the picture shows what was written before it
    s=(a==c)&(b!=a); fl.append((int(s.sum()),i,F[i][0],int((a!=c).sum())))
fl.sort(reverse=True); print(' flash worst (pixels, picture, step, pixels that move)',fl[:6])
if len(sys.argv)>4:
    k_=int(sys.argv[4]) if sys.argv[4]!='-' else fl[0][1]
    sheet([F[j][4] for j in range(k_-2,k_+4)],'o/sprm.png',6)
