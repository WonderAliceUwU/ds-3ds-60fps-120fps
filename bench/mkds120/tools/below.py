# seconds in which a screen gives (nearly) no more pictures than the original's
import sys;sys.path.insert(0,'tools')
from bench120 import *
class A: arm9=4;codes=None;secs=60
g=Game('mkds120'); st,seed,secs=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); seq=chance(seed,secs*60) if seed else script(f"_*{secs*60}")
R=[];PP=[]
for on in(False,True):
    m=machine(g,on,st,A); r=m.cfg[0]; last=None; n=np.zeros((secs,2),int); im={}
    for i,y in enumerate(play(m,seq)):
        q=y.screens()
        if last is not None: n[i//(60*r)]+=[(q[s]!=last[s]).any() for s in(0,1)]
        last=q
        if i%(60*r)==30*r: im[i//(60*r)]=q
    R.append(n);PP.append(im)
o,c=R; ims=[]
for s in(0,1):
    b=[t for t in range(secs) if o[t,s]>=40 and c[t,s]<1.6*o[t,s]]
    print(st,seed,'upper lower'.split()[s],'seconds with movement',int((o[:,s]>=40).sum()),'below',[(t,int(o[t,s]),int(c[t,s])) for t in b][:14],len(b)); ims+=[PP[1][t] for t in b if t in PP[1]][:6]
if ims: sheet(ims,g.out+f'/below_{st}_{seed}.png',12)
