from wm import *
import sys
CO=S+"/../../../games/ben10120/codes.txt"
m=M(2,4,state=sys.argv[1],codes=CO); q=k(sys.argv[2]); m.f(q,n=61); ob=int(sys.argv[3],16)
w=m.ram.view('<u4'); E=[a for a in range(0x3c25ac,0x3c2758,4) if w[a//4]==0xe1a00005]
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    if r[4]==ob: print("M",m.r(0x23c4408),"r5",hex(r[5]),[hex(m.r(r[5]+4*i)) for i in range(3)],"step",m.r(0x23c440c))
for a in E: exec_on(0x2000000+a)
print([hex(a) for a in E]); L.wm_cb(cb); m.f(q,n=2)
