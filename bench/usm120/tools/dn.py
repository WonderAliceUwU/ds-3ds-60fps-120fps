import sys; sys.path.insert(0,'out'); import os; os.environ['ST']='thug0'
from w6 import *
t=h.host('ctl',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
SS=(196,198,199,200,201,202,203,204,230,300)
J=[(s,None,'4') for s in SS]+[(301,None,'4')]+[(s,'out/new.txt','4') for s in (199,200,201,202,203,230,300)]
with T(4) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,VV['down'],first,*j),J)))
for s in (199,200,201,202,203,230,300):
    n=r[(s,'out/new.txt','4')]; print(s,'differs from the original at',[(q,int((n!=r[(q,None,'4')]).sum())) for q in SS])
n,o=r[(200,'out/new.txt','4')],r[(200,None,'4')]; u=np.nonzero((n!=o)&(n!=r[(201,None,'4')]))[0]; a=0x2160000+4*u; print(hex(a[0]),hex(a[-1]),'thug model 0x2258af4-0x225f000: inside',int(((a>=0x2258af4)&(a<0x225f000)).sum()),'of',len(a))
i=(0x2258f70-0x2160000)//4+11
for s in SS: print(s,int(r[(s,None,'4')][i].view('i4')),end='; ')
