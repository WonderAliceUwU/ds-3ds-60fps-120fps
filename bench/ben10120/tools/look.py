from wm import *
import sys
R,A=1,1
m=M(R,A); m.load(sys.argv[1]); keys=sys.argv[2]; n=int(sys.argv[3])
buf=np.zeros(200,"<i4"); po=np.zeros((3000,5),"<i4")
m.f(keys,n=n)
for i in range(4):
    m.f(keys); c=L.wm_polys(m.p,po.ctypes.data,3000); L.wm_regs2d(m.p,buf.ctypes.data)
    o=m.oam.view("<u2").reshape(2,128,4); vis=[[(e,int(a[0]&255),int(a[1]&511),int(a[2]&1023)) for e,a in enumerate(q) if (a[0]>>8&3)!=2] for q in o]
    print("polys",c,"oamA",len(vis[0]),"oamB",len(vis[1]),"dc",hex(int(buf[0])&0xffffffff),hex(int(buf[17])&0xffffffff),"pow",hex(int(buf[34])&0xffff),"A bg",[int(x) for x in buf[5:17]],"B bg",[int(x) for x in buf[22:34]])
    if len(sys.argv)>4:
        for p in po[:c]: print("  P",hex(int(p[0])&0xffffffff),int(p[1]),int(p[2]),p[3]/16,p[4]/16)
        print("  A",vis[0][:40]); print("  B",vis[1][:40])
m.shot(S+"/o/look.png")
