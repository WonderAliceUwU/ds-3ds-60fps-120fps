# objects drawn in one step: class (vtable), draw function, and which functions read the camera or write the display
from wm import *
import sys,collections
seen=collections.Counter()
for st in sys.argv[1:]:
    m=M(1,1); m.load(st); m.f("",n=20)
    exec_on(0x020239ec,0x02023a3c) if 0 else None
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        for off,sz in((0x84,0x88),(0x9c,0xa0)):
            pass
        o=r[0]; 
    # patch-free: hook the two blx sites
    import struct
    for a in range(0x02023938,0x02023bb4,4):
        if (m.r(a)&0x0ffffff0)==0x012fff30: L.wm_exec(a,1)
    calls=[]
    @C.CFUNCTYPE(None,U,C.POINTER(U))
    def cb(pc,r):
        rg=m.r(pc)&15; calls.append((r[rg]&~1,r[0],m.r(r[0]) if r[0]>>24==2 else 0,pc))
    L.wm_cb(cb); m.f("",n=2); exec_off()
    for f,o,v,pc in calls: seen[(st,hex(f),hex(v),hex(pc))]+=1
for a,n in seen.items(): print(*a,n)
