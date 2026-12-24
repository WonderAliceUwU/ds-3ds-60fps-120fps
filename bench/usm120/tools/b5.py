import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from collections import Counter
from concurrent.futures import ThreadPoolExecutor as T
def go(n):
    s,sec,k=J[n]; return n,rec('br'+n,sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,arm9='2')
with T(3) as p:
  for n,d in p.map(go,J):
    for e in('A','AB'):
        b=d[e][:,41]; v=np.where(b>>14==1,b&31,-(b&31)); c=np.diff(v); print(n,e,Counter(c[c!=0].tolist()))
