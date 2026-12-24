import sys;sys.path.insert(0,'tools')
from wm import *
import numpy as np
from collections import Counter,defaultdict
HD={0x4341004A:'JNT',0x5441004D:'SRT',0x5450004D:'PAT',0x4D41004D:'MCOL',0x56410056:'VIS'}
def anims(m):
    w=m.ram.view('<u4'); o=[]
    ok=np.nonzero((w>=0x02000000)&(w<0x02400000)&(w&3==0))[0]
    v=w[(w[ok]-0x02000000)>>2]
    for h,n in HD.items():
        for i in ok[v==h]:
            o.append((n,0x02000000+4*int(i)-8,int(w[i])))
    return o
if __name__=='__main__':
    for st in sys.argv[1:]:
        m=M('mkds120',1,4,st); m.f(n=200)
        A=anims(m); F=[]
        for i in range(240):
            m.f(['A','A+RIGHT','A+LEFT'][i//60%3]); w=m.ram.view('<i4'); F.append([(w[(a-0x02000000)//4],w[(a-0x02000000)//4+1]) for _,a,_ in A])
        F=np.array(F); D=np.diff(F[:,:,0],axis=0)
        print(st,Counter(a[0] for a in A))
        for k,(n,a,r) in enumerate(A):
            if D[:,k].any():
                c=Counter(D[:,k].tolist()).most_common(4)
                rr=m.r(r+4); fl=m.r(r+8)
                print(f' {n} {a:08X} res {r:08X} frames {rr&0xffff if n=="JNT" else (m.r(r+4))&0xffff:4} flags {fl:X} ratio {F[-1,k,1]:X}',[(hex(x&0xffffffff),y) for x,y in c], F[-1,k,0]/4096)
