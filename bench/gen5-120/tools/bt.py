from ab import *
c=codefile(); m=M(2,4,None,c); ims=[];t=[]
for i in range(16):
    m.f(n=60); ims.append(m.scr()); t.append((m.r(0x023CE018),m.r(0x023CE01c),hex(m.regs()[15])))
sheet(ims,"see.png",8); print(t)
