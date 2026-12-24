# brightness and level per step in the original
from wm import *
m=M(1,1,'main'); m.f(0,n=30); p=None
for i in range(300):
    m.f('A' if i<6 else 0)
    v=tuple(hex(m.r(a)) for a in (0x0400006c,0x0400106c)) if False else None
    d=(m.r(0x210e000+0) if False else 0)
    s=m.regs2d() if hasattr(m,'regs2d') else None
    if i==0: print([x for x in dir(m) if x[0]!='_'])
