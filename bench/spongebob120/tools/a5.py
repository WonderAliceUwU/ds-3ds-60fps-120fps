import sys; from wm import *; from collections import Counter
m=M(1,2,sys.argv[1]); m.f(0,n=10)
t=m.r(0x2170edc)
for ev in (0,1,2,3,4,5,6,7,8,9,0xa,0xb,0xc,0xd,0xe,0xf,0x10,0x11,0x12,0x13,0x14,0x15,0x16):
    head=t+ev*12; n=m.r(head); L=[]
    # node pointers are obj+4 ; head sentinel address+? 
    for _ in range(80):
        if n==0 or not 0x2000000<=n<0x2400000: break
        o=n-4 if n!=head else None
        if o is None: break
        vt=m.r(o)
        if not 0x2000000<=vt<0x2200000: break
        L.append((hex(o),hex(vt),hex(m.r(vt+8)),m.r(o+0x10)>>16)); n=m.r(o+4)
    print(hex(ev),L)
