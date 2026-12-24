from ab import *
import sys
p=S+"/../%s120/%s.mln"%(G,sys.argv[1]); m=M(2,4,p,S+"/%s_all.txt"%G); m.f(n=20)
for i in range(16):
    m.f("DOWN"); r=np.zeros(35,"<i4"); L.wm_regs2d(m.p,r.ctypes.data); o=m.oam.view('<u2').reshape(2,128,4)[0]
    print(i,"scr",[(int(r[5+q])&511,int(r[9+q])&511) for q in range(4)],[(j,int(x[1]&511),int(x[0]&255),hex(int(x[2]))) for j,x in enumerate(o) if (x[0]>>8&3)!=2 and (x[0]&255)<192][:4])
