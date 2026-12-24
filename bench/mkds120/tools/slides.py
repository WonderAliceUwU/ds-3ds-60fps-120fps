# every sliding texture as the library gets it: half-way value against its two real neighbours
import sys,ctypes;sys.path.insert(0,'tools')
from wm import *; from collections import defaultdict
import numpy as np
st=sys.argv[1]; m=M('mkds120',2,4,st,True); m.f(n=400); V=defaultdict(list); cur=[0,0,0]
HALF=0x021D18FC
def rr(p):
    return int(m.dtcm.view('<u4')[(p&0x3fff)//4]) if 0x027E0000<=p<0x027E4000 else m.r(p)
def rd(p): 
    f=rr(p)&7; s=lambda x:x-(1<<32) if x>>31 else x
    return f,s(rr(p+0x18)),s(rr(p+0x1C)),rr(p+0x20),s(rr(p+0x24)),s(rr(p+0x28))
def cb(pc,r):
    if pc==0x02015788: cur[0],cur[1]=r[1],r[2]
    else: V[cur[0],cur[1]&0xffff].append((m.r(HALF),m.r(0x021D1800),m.r(cur[0]))+rd(r[4]))
c=CALLBACK(cb); exec_on(0x02015788,0x020157AC); L.wm_cb(ctypes.cast(c,ctypes.c_void_p))
for i in range(1200): m.f(['A','A+RIGHT','A','A+LEFT'][i//80%4]); events()
hooks_off()
for (o,k),v in V.items():
    v=[x for i,x in enumerate(v) if i==0 or x[:3]!=v[i-1][:3]]; bad=0;ok=0;mv=0;ex=[]
    for a,h,z in zip(v,v[1:],v[2:]):
        if (a[0],h[0],z[0])!=(0,1,0) or z[1]!=h[1] or a[1]+1!=z[1]: continue
        for c in (4,5,7,8):
            d=z[c]-a[c]; 
            if c>6: d=((d+2048)&4095)-2048
            if not d: continue
            mv+=1; e=h[c]-(z[c]-d/2)
            if abs(e)<=1: ok+=1
            else: bad+=1; ex.append((d,h[c]-z[c]))
    print(st,f'{o:08X} mat{k} moves {mv} half {ok} whole {bad}',set(ex) if len(set(ex))<5 else list(set(ex))[:4])
if len(sys.argv)>2:
    o,k=int(sys.argv[2],16),int(sys.argv[3]); v=V[o,k]
    v=[x for i,x in enumerate(v) if i==0 or x[:3]!=v[i-1][:3]]
    z=[i for i in range(2,len(v)) if v[i][0]==0 and v[i-1][0]==1 and any(abs(2*(v[i-1][c]-v[i][c])+(((v[i][c]-v[i-2][c]+2048)&4095)-2048))>3 for c in(7,8))][:3]
    for i in z: print(*[ (x[0],x[1],hex(x[2]),x[3:]) for x in v[i-6:i+4]],sep='\n'); print()
