"""rate.py state "keys*n ...": distinct pictures per screen, which frames change, disp regs, 3D polygon counts/swap"""
import sys; from wm import *
m=M(int(os.environ.get("R","1")),int(os.environ.get("A","1")),sys.argv[1],os.environ.get("CODES")); p=m.scr(); ch=[];regs=np.zeros(43,"<i4");pl=set()
ob=np.zeros(5*4096,"<i4")
for it in sys.argv[2].split():
    k_,_,c=it.partition("*");t=None;ks=0
    if "," in k_: t=tuple(map(int,k_.split(",")))
    elif k_!="_": ks=k_
    for _ in range(int(c or 1)):
        m.f(ks,t);q=m.scr();ch.append([(q[i]!=p[i]).any() for i in(0,1)]);p=q
        pl.add(L.wm_polys(m.p,ob.ctypes.data,4096))
c=np.array(ch).astype(int)
for i in(0,1):print("up  " if i==0 else "low ",c[:,i].sum(),"/",len(c),"".join(map(str,c[-120:,i])))
L.wm_regs2d(m.p,regs.ctypes.data);r=regs.view("<u4")
def eng(e): b=r[e*17:e*17+17];return "DISPCNT %08X BGCNT %s x %s y %s"%(b[0]," ".join("%x"%x for x in b[1:5]),b[5:9].tolist(),b[9:13].tolist())
print(eng(0));print(eng(1));print("pow",hex(r[34]),"polys",sorted(pl)[:6],sorted(pl)[-3:])
