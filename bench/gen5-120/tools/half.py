# title: is every other camera the middle of its neighbours, and do whole ones equal the original's?
from ab import *
c=codefile(); site,off=(0x0204A664,32) if G=="white2" else (0x02048ad0,32)
def cams(refresh,x,n,cd):
    m=M(refresh,x,"title120" if refresh==2 else "title",cd); r=[]
    m.f(n=40)
    def cb(pc,q): r.append([m.r(q[0]+off+4*i) for i in range(9)])
    f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(site); L.wm_cb(f); m.f(n=n); L.wm_cb(C.CFUNCTYPE(None,U,C.POINTER(U))(0)) if 0 else None
    exec_off(); return np.array(r,dtype=np.uint32).astype(np.int32).astype(int)
for x in(4,2):
    a=cams(2,x,400,c)
    for p in(0,1):
        w=a[p::2]; h=a[p+1::2][:len(w)-1]; e=np.abs(h-(w[:-1]+w[1:])/2).max(1); print("x",x,"parity",p,"draws",len(a),"distance from the middle: max",e.max(),"mean",e.mean())
