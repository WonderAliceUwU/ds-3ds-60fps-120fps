from lk import *
g=keyfn("0.6:A:.1 1.6:A:.1 2.6:A:.1 9:A:.1"); m=M(1,4,"ev_trainer_0"); assert m.r(0x020515D4)&0xffff==0x1c15
m.w(0x020515D4,m.r(0x020515D4)&0xffff0000|0x1c0d); ims=[]; nx=0; n=0
while m.t<34:
    m.f(*g(m.t))
    if m.t>9.2 and not n: m.save(S+"/st/bd0.mln"); n=1
    if m.t>=nx: ims.append(m.scr()); nx+=1
m.save(S+"/st/bd1.mln"); sheet(ims,"o/dbl.png",9)
