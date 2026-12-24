import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from glb import *
n,i0,k,rf=A[0],int(A[1]),int(A[2]),int(A[3]); st,seq=SC[n]; m=M(rf,4,st,c if rf==2 else None); t=0
MT=0x02040860 if G=="black" else int(os.environ.get("MT","0"),0)
def cb(pc,r):
    if i0<=t<i0+k: print(t,"line",m.rh(0x04000006),"layer",r[0],"lr %x"%r[14],"mtx",[hex(m.sp(r[1]+4*q)) for q in range(4)],"centre",r[2],r[3],"tasks",m.r(0x023CE024),"stack",m.st(r[13],24)[:7])
f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(MT); L.wm_cb(f)
for k_,tc,s in seq:
    for _ in range(rf*s):
        if t>i0+k: raise SystemExit
        m.f(k_,tc); t+=1
