import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
def go(a):
    n,ar=a; s,sec,k=J[n]; return n,ar,rec(f'mc{n}{ar}',sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9=ar,codes=None if ar=='orig' else 'out/new.txt') if ar!='orig' else rec(f'mc{n}{ar}',sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9='2')
with T(2) as p:
    for n,ar,d in p.map(go,[(n,a) for n in ('lev','opt') for a in ('orig','0','2','1')]):
        # when each fade starts: brightness leaves 0 or 16
        b=d['A'][:,41]&31; t=d['t']/1e6; ev=[round(float(t[i+1]),2) for i in range(len(b)-1) if b[i] in(0,16) and b[i+1]!=b[i]]
        w=(t>2)&(t<4) if n=='lev' else (t>10.2)&(t<13); x=d['oam'][w]; s=(t[w][-1]-t[w][0])
        print(n,ar,'hz120 %.0f%%'%(100*(d['now']==2).mean()),'pictures of sprites/s %.0f'%((x[1:]!=x[:-1]).any((1,2)).sum()/s),'fades',ev)
