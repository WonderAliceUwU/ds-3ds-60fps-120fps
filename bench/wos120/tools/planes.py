"""planes.py state script n : comics at 120: every plane of the 3D picture against its straight path, holes, and flashes"""
from lib import *
import sys
def run(st,sc,n,verb=True):
    m=M(0,4,None if st=='-' else st,C_); F=[]
    for i,(q,t) in enumerate(seq(sc,n)):
        t1=m.t+1/59.82610
        while m.t<t1-1e-4:
            m.f(q,t); b=np.zeros((2048,5),'<i4'); k_=L.wm_polys(m.p,b.ctypes.data,2048); p={}
            for x in b[:k_]: p.setdefault(int(x[1]),[]).append((int(x[3])/16,int(x[4])/16))
            F.append((p,m.scr()[0]))
    # position of a plane = x of its tiles modulo 32 px, unwrapped
    keys=set(k_ for p,_ in F for k_ in p); c=collections.Counter(); worst=[]
    for k_ in keys:
        X=[(np.median([ (x)%512 for x,y in p[k_]]) if 0 else min(x for x,y in p[k_]), len(p[k_])) if k_ in p else None for p,_ in F]
        U=[];off=0
        for a,b in zip(X,X[1:]):
            U.append(None if a is None or b is None else (b[0]-a[0]+256)%512-256)
        # one step = 4 pictures: moves inside must be equal
        for i in range(0,len(U)):
            if U[i] is None: continue
            c['moves']+=U[i]!=0
        S_[k_]=X
    fl=[]
    for i in range(1,len(F)-1):
        a,b,d=F[i-1][1],F[i][1],F[i+1][1]; s=(a==d)&(b!=a); fl.append((int(s.sum()),i,sorted(set(int(x) for x in np.nonzero(s)[1]))[:4]))
    fl.sort(reverse=True); print(st,sc[:30],'pictures',len(F),'planes',len(keys),'worst flashes (pixels, picture, columns)',fl[:5])
    return F
S_={}
F=run(sys.argv[1],sys.argv[2],int(sys.argv[3]))
for k_,X in S_.items(): print(hex(k_),[round(x[0]*1,2) if x else None for x in X[20:60]])
