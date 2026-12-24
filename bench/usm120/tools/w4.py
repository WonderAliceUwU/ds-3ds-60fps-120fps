import sys,os; sys.path[:0]=['out','games/usm120/notes']
import same_state as S, w2, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
h=S.h; n=int(sys.argv[1]); v=sys.argv[2]; st=sys.argv[3] if len(sys.argv)>3 else 'thug'
t=h.host('g',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(None,'2'),(None,'4'),(None,'1'),('out/new.txt','4')]
with T(4) as p: r=list(p.map(lambda j:S.heap(st,w2.V[v],first,n,*j),J))
print('orig x4',int((r[0]!=r[1]).sum()),'orig x1',int((r[0]!=r[2]).sum()),'new',int((r[0]!=r[3]).sum()))
for k in (1,3):
    d=np.nonzero(r[0]!=r[k])[0]
    if len(d)==0: continue
    a=0x2160000+4*d; g=np.split(np.arange(len(a)),np.nonzero(np.diff(a)>64)[0]+1); print(J[k],len(g),'groups')
    for x in g[:25]: print('  ',hex(a[x[0]]),hex(a[x[-1]]),len(x),[(hex(r[0][d[i]]),hex(r[k][d[i]])) for i in x[:4]])
