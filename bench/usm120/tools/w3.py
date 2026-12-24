import sys,os; sys.path[:0]=['out','games/usm120/notes']
import same_state as S, w2, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
h=S.h
codes,arms,vs,steps=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(','),[int(x) for x in sys.argv[4].split(',')]
st=os.environ.get('ST','thug')
t=h.host('f'+str(os.getpid()),.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(v,n,c,a) for v in vs for c,a in [(None,'2')]+[(None if codes=='-' else codes,a) for a in arms] for n in steps]
import copy
def go(j):
    v,n,c,a=j; return S.heap(st+'' ,w2.V[v],first,n,c,a)
# tags carry state+steps+codes+arm9: one variant at a time
for v in vs:
    with T(int(os.environ.get('JOBS','2'))) as p: r=list(p.map(go,[j for j in J if j[0]==v]))
    k=len(steps)
    for i,a in enumerate(arms,1): print(f'{codes[-7:]:8s}{v:8s} x{a}',[int((r[q]!=r[i*k+q]).sum()) for q in range(k)],flush=True)
    if v==vs[0]: print('   words moved in the original between those steps',[int((r[q]!=r[q-1]).sum()) for q in range(1,k)])
