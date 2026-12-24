# pictures of the new codes against the last ones, same ARM9: real pictures must be identical, both screens
import sys;sys.path.insert(0,'tools')
from wm import *
import numpy as np
S='<temp>/'
st,x,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); K=sys.argv[4].split() if len(sys.argv)>4 else ['A','A','A+RIGHT','A+R+RIGHT','A+LEFT','A+R+LEFT']
def run(c):
    m=M('mkds120',2,x,st,c); m.f(n=20); out=[]
    for i in range(secs*120):
        k=K[(i//90)%len(K)] if i%90<int(sys.argv[5] if len(sys.argv)>5 else 90) else 0
        m.f(k); out.append((m.now,m.screens().copy() if 0 else m.screens()))
    return out
a=run(S+'old.txt'); b=run(True)
d=np.array([[(p[1][s]!=q[1][s]).sum() for s in(0,1)] for p,q in zip(a,b)])
par=min((0,1),key=lambda p:(d[p::2]>0).sum())
print(f'{st} x{x} at 120: {np.mean([q[0]==2 for q in b])*100:.0f}% real pictures {len(d[par::2])} different {(d[par::2]>0).any(1).sum()}; half-way {len(d[1-par::2])} different {(d[1-par::2]>0).any(1).sum()}, pixels {np.median(d[1-par::2,0]):.0f} max {d[1-par::2].max()}', np.nonzero((d[par::2]>0).any(1))[0][:6])
w=np.argsort(-d[:,0])[:3]; print(w,d[w,0])
i=int(w[0]); sheet([a[i-1][1],a[i][1],a[i+1][1],b[i-1][1],b[i][1],b[i+1][1]],S+'pp.png',6)
