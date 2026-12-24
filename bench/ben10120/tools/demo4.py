# demo.py R: the attract demo from the title: camera and draw list by step
from exact import *
R=int(sys.argv[1]); m=M(R if R<3 else 1,1 if R==1 else (2 if R==4 else 4),codes=CO if R==2 else None); o=[];on=[0]
@C.CFUNCTYPE(None,U,C.POINTER(U))
def cb(pc,r):
    a=m.r(0x2001004); s=m.r(a+0x100); v=m.r(s) if s>>24==2 else 0
    if v==0x21ae81c or on[0]:
        on[0]=1; ob=[]
        o.append((v,m.r(0x21d8b0c),m.r(0x21d8b10),m.r(m.r(0x21d9318)) if 0 else 0))
while not on[0]and m.t<30:
    m.f(0); a=m.r(0x2001004); s=m.r(a+0x100) if a>>24==2 else 0
    if s>>24==2 and m.r(s)==0x21ae81c: break
print(R,"level at",round(m.t,2)); t0=m.t
exec_on(0x204027c); L.wm_cb(cb); pol=[]
while m.t-t0<float(sys.argv[2]): m.f(0)
np.save(f"{S}/o/demo{R}.npy",np.array(o,'i8')); print(R,len(o),"steps",[(i,hex(o[i][0])) for i in range(1,len(o)) if o[i][0]!=o[i-1][0]][:6]); m.save(f"{S}/st/demoend{R}.mln")
