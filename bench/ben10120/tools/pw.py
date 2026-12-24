# pw.py STATE: display registers by VBlank, original and 120
from exact import *
for R,A,co in((1,1,None),(2,4,CO)):
    m=M(R,A,state=sys.argv[1],codes=co); m.f(0,n=60); o=[]
    for i in range(8):
        m.f(0); a=np.zeros(43,'i4'); L.wm_regs2d(m.p,a.ctypes.data); b=np.zeros((2048,5),'i4'); n=L.wm_polys(m.p,b.ctypes.data,2048)
        o.append((*[hex(int(a[x])&0xffffffff) for x in (34,0,17)],"cap",hex(m.r(0x4000064)),"polys",n,"mode",m.r(0x23c4408) if R==2 else ""))
    print("R",R); [print("  ",*x) for x in o]
