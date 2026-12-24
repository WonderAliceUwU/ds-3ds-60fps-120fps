from ab import *
c=codefile(); m=M(2,4,"title120",c); m.f("START",n=12); m.f(n=700); ims=[m.scr()]
for i in range(2): m.f("A",n=12); m.f(n=900); ims.append(m.scr())
m.f("X",n=12); m.f(n=150); ims.append(m.scr()); print(m.r(0x023CE018),m.r(0x023CE014),hex(m.regs()[15])); sheet(ims,"see.png",4)
