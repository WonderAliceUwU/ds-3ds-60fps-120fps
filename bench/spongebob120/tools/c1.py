"""first run: state, frames; prints D and pictures"""
import sys; from wm import *
D=0x023C3000
st=sys.argv[1]; n=int(sys.argv[2]); rf=int(sys.argv[3]) if len(sys.argv)>3 else 2
C="repo/games/spongebob120/codes.txt"
m=M(rf,4 if rf==2 else 2,None if st=="-" else st,C)
ch=0;last=None;ims=[]
for i in range(n):
    m.f(k("RIGHT") if len(sys.argv)>4 and i>40 else 0); s=m.scr(); c=last is not None and (s!=last).any(axis=(1,2)); last=s
    if i<24 or i%30==0: print(i,m.now,c,[m.r(D+4*j) for j in range(18)],"n",[m.r(x) for x in (0x023C2E00,)], m.r(0x0217116C), m.r(m.r(0x02170F14)+0x14))
    ch+=bool(np.any(c))
    if i%8==0:ims.append(s)
print("changed",ch,n); sheet(ims[-16:],"o/c1.png",8)
