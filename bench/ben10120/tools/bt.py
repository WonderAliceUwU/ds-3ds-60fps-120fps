# bt.py STATE KEYS ADDR...: return addresses on the stack when each address runs
from wm import *
import sys
m=M(1,1); m.load(sys.argv[1]); m.f(sys.argv[2],n=5)
A=[int(x,16) for x in sys.argv[3:]]; seen=set()
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    if pc in seen: return
    seen.add(pc); sp=r[13]; o=[]
    for i in range(160):
        v=m.sp(sp+4*i)
        if (0x02000000<=v<0x021a0000 or 0x01ff8000<=v<0x02000000):
            w=v&~1
            if v&1:
                h=m.rh(w-2); h0=m.rh(w-4)
                if (h&0xf800)==0xf800 or (h&0xf801)==0xe800 and (h0&0xf800)==0xf000 or (h&0xff80)==0x4780: o.append(hex(v))
            elif (int(m.r(w-4) if w>>24!=1 else 0)>>24&0xf) in(0xb,) or w>>24==1: o.append(hex(v))
    print(hex(pc),"line",m.r(0x04000004)>>16,"lr",hex(r[14]),"r0-3",[hex(r[i]) for i in range(4)],"sp",hex(sp),o)
for a in A: exec_on(a)
L.wm_cb(cb); m.f(sys.argv[2],n=3)
