# st120.py: a state saved at 120 (both halves of a step) goes on equal; a state from 120 loaded without the codes; ARM9 x2 steps per second
from exact import *
m=M(2,4,state="b1_3",codes=CO); m.f(k("RIGHT"),n=101)
for h in(0,1):
    m.f(k("RIGHT")); m.save(f"s120_{h}"); q=[]
    a=M(2,4,state=f"s120_{h}",codes=CO)
    for i in range(240): a.f(k("RIGHT") if i%80<60 else k("A"))
    print("state",h,"hz",a.r(0x23c4400),"step counter",a.r(0x21d85d4),"rate",a.now)
    b=M(1,1,state=f"s120_{h}",codes=None); n0=b.r(0x21d85d4)
    for i in range(240): b.f(k("RIGHT") if i%80<60 else k("A"))
    print("  without 120 display: steps in 240 frames",b.r(0x21d85d4)-n0, "frame changes", sum((lambda x:(b.f(k("LEFT")),(b.scr()!=x).any())[1])(b.scr()) for _ in range(20)))
for A in(1,2,4):
    for st in("b1_3","b2_5","map"):
        c=M(2,A,state=st,codes=CO); c.f(0,n=30); n0=c.r(0x21d85d4); c.f(k("RIGHT"),n=240); print("ARM9 x",A,st,"steps in 2 s",c.r(0x21d85d4)-n0,"of 120")
