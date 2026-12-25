"""double battle: a trainer's battle turned into one against two; states bd0 (start) and bd1 (menu)"""
from lk import *
g=keyfn("0.2:RIGHT:1.5 4:A:.1 5:A:.1 6:A:.1"); m=M(1,4,"evtr"); m.w(0x02051378,m.r(0x02051378)&0xffff0000|0x1c4e); ims=[]; nx=0; n=0
while m.t<22:
    m.f(*g(m.t))
    if m.t>7.2 and not n: m.save(S+"/st/bd0.mln"); n=1
    if m.t>=nx: ims.append(m.scr()); nx+=1
m.save(S+"/st/bd1.mln")
g=keyfn("0.3:128,70:.1 1.5:60,55:.1 2.7:60,60:.1 4:128,70:.1 5.2:60,55:.1 6.4:190,60:.1"); t=m.t
while m.t-t<18:
    m.f(*g(m.t-t))
    if m.t>=nx: ims.append(m.scr()); nx+=1
sheet(ims,"o/dbl.png",10)
