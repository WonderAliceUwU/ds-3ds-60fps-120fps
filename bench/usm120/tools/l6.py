import sys; sys.path.insert(0,'out'); import os; os.environ['ST']='boss5'
from w6 import *
t=h.host('ctl',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(s,None,'4') for s in (212,216,219,220,221,222,223,226,227,280,281)]+[(220,None,'2')]+[(s,'out/new.txt','4') for s in (212,216,220,221,222,226,280)]
with T(4) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,VV['r4'],first,*j),J)))
un=lambda s:(r[(s,'out/new.txt','4')]!=r[(s,None,'4')])&(r[(s,'out/new.txt','4')]!=r[(s+1,None,'4')])
for s in (220,221,222,226,280): print(s,int(un(s).sum()))
print('orig x2/x4',int((r[(220,None,'2')]!=r[(220,None,'4')]).sum()))
n,o,q,m=(r[k] for k in ((220,'out/new.txt','4'),(220,None,'4'),(219,None,'4'),(221,None,'4'))); w=np.nonzero(un(220))[0]; a=0x2160000+4*w
print('equal to orig 219',int((n[w]==q[w]).sum()),'moved in the original 220->221',int((o[w]!=m[w]).sum()))
for g in np.split(np.arange(len(a)),np.nonzero(np.diff(a)>0x100)[0]+1): print(hex(a[g[0]]),hex(a[g[-1]]),len(g),[(hex(q[w[i]]),hex(o[w[i]]),hex(m[w[i]]),hex(n[w[i]])) for i in g[:3]])
