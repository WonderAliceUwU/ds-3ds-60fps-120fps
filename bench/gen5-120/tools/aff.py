import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
n,i0,k=A[0],int(A[1]),int(A[2]); st,seq=SC[n]; m=M(2,4,st,c); t=0; W=0x02146A44 if G=="black" else 0x0214194C
for k_,tc,s in seq:
    for _ in range(2*s):
        m.f(k_,tc)
        if i0<=t<i0+k:
            g=np.zeros(35,'<i4'); L.wm_regs2d(m.p,g.ctypes.data); w=m.r(W)+8
            print(t,"ready",m.r(0x023CE00C),"FA %x pend %x"%(m.r(0x023CE038),m.r(0x023CE010)),"ref",g[30:34],"|",[(l,[hex(m.r(w+0x2C*l+o)) for o in(0xC,0x10,0x18,0x1C,0x20,0x24,0x28)],hex(m.r(w+0x2C*l+0x14))) for l in(5,6,7) if m.r(w+0x2C*l+0x1C) not in(0,0x1000)],[hex(m.r(0x023CEC00+32*6+4*q)) for q in range(7)])
        t+=1
