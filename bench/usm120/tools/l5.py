import sys; sys.path.insert(0,'out'); import os; os.environ['ST']='lev5'
from w6 import *
t=h.host('ctl',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(s,None,'4') for s in (127,128,129,130,131,132)]+[(130,None,'2'),(130,'out/new.txt','4'),(3,None,'4'),(3,'out/new.txt','4'),(20,None,'4'),(20,'out/new.txt','4')]
with T(4) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,VV['r1'],first,*j),J)))
n=r[(130,'out/new.txt','4')]; o=r[(130,None,'4')]
print('vs orig x4 at',[(s,int((n!=r[(s,None,'4')]).sum())) for s in range(127,133)],'orig x2/x4',int((o!=r[(130,None,'2')]).sum()),'early',[int((r[(s,None,'4')]!=r[(s,'out/new.txt','4')]).sum()) for s in (3,20)])
w=np.nonzero(n!=o)[0]; a=0x2160000+4*w
for g in np.split(np.arange(len(a)),np.nonzero(np.diff(a)>0x100)[0]+1): print(hex(a[g[0]]),hex(a[g[-1]]),len(g),[(hex(o[w[i]]),hex(n[w[i]])) for i in g[:5]])
h.host('l5',3,'--state-in',h.state('lev5'),'--gkeys',VV['r1'],'--shot','.5,1,1.5,2,2.5,2.9',arm9='4'); from act import sheet; sheet('l5','out/usm/l5.png',6,.5)
