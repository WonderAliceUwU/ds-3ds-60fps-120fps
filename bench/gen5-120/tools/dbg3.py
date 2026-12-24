from ab import *
c=codefile(); m=M(2,4,"title120",c); m.f(n=9)
def cb(pc,r):
    if pc==0x02048ad0: print("cam",[hex(m.r(r[0]+4*i)) for i in range(8,17)], "line",m.rh(0x04000006))
    if pc==0x02047a60: 
        an=m.r(m.r(r[0]+8)); print("  obj frame",hex(m.r(m.r(an+4))))
    if pc==0x020479bc: print("SWAP",m.rh(0x04000006))
    if pc==0x023de700: cb.n+=1; print("     jnt",hex(m.r(r[1]))) if cb.n%40==1 else 0
cb.n=0
f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb)
exec_on(0x02048ad0,0x02047a60,0x020479bc,0x023de700); L.wm_cb(f)
for i in range(4): print("--frame"); m.f()
