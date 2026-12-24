# HALFTURN against the exact answer: random turns, run on the emulated ARM9 by calling MATRIX' formula through the stream is hard: capture words sent
from wm import *
import sys
A=sys.argv[:]; sys.argv=['x',A[1],A[2],A[3]]
from cmp import *
import subprocess
lab=dict((b,int(a,16)) for a,b in (l.split() for l in subprocess.run(['./py','repo/games/bakugan120/notes/build_codes.py','--labels'],capture_output=True,text=True).stdout.splitlines()))
N=int(A[3]); m=M(2,4,A[1],CODES); step=[0]; Q=[]; cur=[None]
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r):
    R=arr(r,64,'<u4')
    if pc==0x2020ab4: step[0]+=1
    elif pc==lab['HALFTURN']: 
        rd=lambda a:np.array([m.r(a+4*i) for i in range(9)],'<u4').astype('<i4').reshape(3,3)/4096
        cur[0]=(rd(int(R[5])),rd(int(R[7])),[]); Q.append(cur[0])
exec_off(); exec_on(0x2020ab4,lab['HALFTURN']); L.wm_cb(C.cast(cb,P)); mem_on(0x04000400,0x04000404)
W=[]
sz=[]
while step[0]<N:
    a=len(Q); k_,t=inp(step[0]); m.f(k_,t); e=m.events(); e=e[(e['addr']==0x4000400)]
    v=e[(e['pc']>=lab['HALFTURN'])&(e['pc']<lab['POINT'])]['val'].astype('<i4')
    for j,q in enumerate(Q[a:]): W.append((q[0],q[1],v[9*j:9*j+9].reshape(3,3)/4096 if len(v)>=9*j+9 else None))
er=[];an=[]
for a,b,h in W:
    if h is None: continue
    M_=(a+b)/2; u,s,vt=np.linalg.svd(M_); er.append(np.abs(u@vt-h).max()); an.append(s.min())
print(A[1:],'half turns',len(W),'worst number off',max(er) if er else None,'smallest squash that an average had',min(an) if an else None)
