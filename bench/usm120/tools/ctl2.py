import sys; sys.path.insert(0,'out'); import os; os.environ['ST']='str55'
from w6 import *
t=h.host('ctl',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
S_=[190,204,220,236,250,320]
J=[(s,None,a) for s in S_ for a in ('2','4')]+[(s+1,None,'4') for s in S_]+[(s,'out/new.txt',a) for s in S_ for a in ('4','2')]
with T(4) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,VV['r1'],first,*j),J)))
for s in S_:
    n=r[(s,'out/new.txt','4')]; o=r[(s,None,'4')]; d=(n!=o)&(n!=r[(s+1,None,'4')]); w=np.nonzero(o!=r[(s,None,'2')])[0]
    a=0x2160000+4*w; g=np.split(a,np.nonzero(np.diff(a)>0x400)[0]+1) if len(a) else []
    print(s,'new x4 vs orig x4 unexplained',int(d.sum()),'| orig x4 vs x2',len(w),[(hex(x[0]),hex(x[-1]),len(x)) for x in g][:8])
