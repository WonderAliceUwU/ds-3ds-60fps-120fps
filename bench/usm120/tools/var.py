import sys;sys.path.insert(0,'out')
import ramcmp as r,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as T
st,K,secs,steps=sys.argv[1:5]; V=[tuple(v.split('@')) for v in sys.argv[5].split(',')]   # o@1,o@4,x@4
def f(i):
    v,a=V[i]; return r.run(st,K,secs,steps,f'v{sys.argv[6] if len(sys.argv)>6 else ""}{i}',v,a)
with T(4) as p: list(p.map(f,range(len(V))))
t=sys.argv[6] if len(sys.argv)>6 else ''
def rd(i,d):
    a=np.fromfile(f'{r.R}/out/usm/v{t}{i}{V[i][0]}_g{d}.ram','<u4'); a[0xa1a98//4:0xa77c0//4]=0; return a
for d in steps.split(','):
    A=[rd(i,d) for i in range(len(V))]
    print(d,{f'{"@".join(V[i])}-{"@".join(V[j])}':int((A[i]!=A[j]).sum()) for i in range(len(V)) for j in range(i)})
for i in range(len(V)):
    for d in steps.split(','): os.remove(f'{r.R}/out/usm/v{t}{i}{V[i][0]}_g{d}.ram')
