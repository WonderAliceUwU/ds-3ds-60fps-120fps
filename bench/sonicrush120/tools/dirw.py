from cmp import *
import sys,collections
z=sys.argv[1]; m=M(1,2,state=z); c=collections.Counter(); r=random.Random(5); key=0
for lo,hi in ((0x04000000,0x04000070),(0x04001000,0x04001070)):
    mem_on(lo,hi); L.wm_evclr()
    for i in range(200):
        if i%20==0:key=rk(r,0)
        m.f(key)
        for e in m.events():
            pc=int(e["pc"])
            if 0x02030060<=pc<0x02030260 or pc<0x02000000 or 0x01FF0000<=int(e["lr"])<0x02000000 or pc in(0x200830c,): continue
            c[(hex(pc),hex(int(e["lr"])),hex(int(e["addr"])))]+=1
    mem_off()
print(z,[k_+(v,) for k_,v in c.items() if k_[2][-3:] not in("060",)])
