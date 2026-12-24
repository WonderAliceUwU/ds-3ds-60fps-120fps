import sys; A=sys.argv[1:]; sys.argv[1:]=[]
from tour import *
SC2=__import__("scn").SC2; SC.update(SC2); n,i0,k=A[0],int(A[1]),int(A[2]); SC["pre"]=("prebat",[("LEFT",None,60),(0,None,700)]); st,seq=SC[n]; m=M(1,4,st); t=0
SB=0x0207D59C if G=="black" else 0x020749F8
def cb(pc,r):
    if i0<=t<i0+k: print(t,"line",m.rh(0x04000006),"reg %x"%r[0],"lr %x"%r[14],"mtx",[hex(m.sp(r[1]+4*q)) for q in range(4)],"c",r[2],r[3],"xy",[m.sp(r[13]+4*q) for q in(0,1)],"stk",m.st(r[13],30)[:8])
f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(SB); L.wm_cb(f)
for k_,tc,s in seq:
    for _ in range(s):
        if t>i0+k: raise SystemExit
        m.f(k_,tc); t+=1
