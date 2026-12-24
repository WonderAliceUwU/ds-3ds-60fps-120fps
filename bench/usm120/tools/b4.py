import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
def go(n):
    s,sec,k=J[n]; return n,rec('ct'+n,sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9='2',codes='out/cnt.txt')
with T(3) as p:
  for n,d in p.map(go,J):
    print('####',n)
    for s in np.arange(0,d['t'][-1]/1e6,1):
        x=d[(d['t']>=s*1e6)&(d['t']<(s+1)*1e6)]
        ch=(x['oam'][1:]!=x['oam'][:-1]).any((1,2)).sum(); print(f"{s:.0f}: steps {(x['st'][1:]!=x['st'][:-1]).sum()} oam {ch} per {set(x['per'].tolist())} lim {set((x['lim']&255).tolist())} vb {x['vc'][-1]-x['vc'][0]}",end=' | ')
    print()
