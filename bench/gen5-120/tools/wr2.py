import sys,collections
from wm import *
m=M(1,1); 
for i in range(110):
    m.f(n=20); m.f("START" if i>40 else 0,n=4)
ims=[m.scr()]
def rep(t):
    c=collections.defaultdict(collections.Counter)
    for x in m.events(): c[(int(x['pc']),int(x['lr']))][(int(x['addr'])&0x10FF,'V' if x['line']>=192 else 'd')]+=1
    print("==",t); [print(f"{p:08X} lr {l:08X}",dict(v)) for (p,l),v in sorted(c.items())]
m.save("menu")
for b in (0x04000000,0x04001000): mem_on(b+0x10,b+0x40,1); mem_on(b+0x6C,b+0x70,1)
for i in range(5): m.f("DOWN",n=5); m.f(n=20)
rep("menu"); ims.append(m.scr())
m.load("menu")
for i in range(8): m.f("A",n=6); m.f(n=100); ims.append(m.scr())
rep("cont"); m.save("field")
m.f("X",n=6); m.f(n=60); ims.append(m.scr()); rep("X"); m.save("xmenu"); sheet(ims,"see.png",12)
