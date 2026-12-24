import sys,os; sys.path[:0]=['out','games/usm120/notes']
import same_state as S, w2, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
h=S.h; n=95; st='thug'
t=h.host('g',.05,'--state-in',h.state(st),'--watch',h.STEPS); first=int(next(l for l in t.splitlines() if l.startswith('W ')).split()[3])
J=[(k,None,'2') for k in range(n-4,n+4)]+[(k,'out/new.txt','4') for k in range(n-2,n+2)]+[(k,None,'2') for k in (2,40)]+[(2,'out/new.txt','4'),(40,'out/new.txt','4'),(8,None,'2'),(8,'out/new.txt','4')]
with T(4) as p: r=dict(zip(J,p.map(lambda j:S.heap(st,w2.V['up'],first,*j),J)))
sl=slice((0x2258af4-0x2160000)//4,(0x225f000-0x2160000)//4)
for k in range(n-2,n+2):
    x=r[(k,'out/new.txt','4')][sl]; print('new',k,'vs orig',[(m,int((x!=r[(m,None,'2')][sl]).sum())) for m in range(n-4,n+4)])
print('orig moves/step',[int((r[(m,None,'2')][sl]!=r[(m+1,None,'2')][sl]).sum()) for m in range(n-4,n+3)])
print('early',[(k,int((r[(k,None,'2')]!=r[(k,'out/new.txt','4')]).sum())) for k in (2,8,40)])
a=0x2258f70; i=(a-0x2160000)//4
for m in range(n-4,n+4): print('orig',m,r[(m,None,'2')][i:i+12].view('i4').tolist())
for k in range(n-2,n+2): print('new',k,r[(k,'out/new.txt','4')][i:i+12].view('i4').tolist())
