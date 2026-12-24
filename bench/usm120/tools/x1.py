import sys; sys.path.insert(0,'out'); from io_ import *
from concurrent.futures import ThreadPoolExecutor as T
def go(a):
    s,r=a; h_=h.host(f'x{s}{r}',12,'--state-in',h.state(s),'--keys',h.random_keys(4,12),codes='out/new.txt',arm9=r); return s,r,[l for l in h_.splitlines() if 'images' in l]
with T(4) as p:
    for r in p.map(go,[(s,r) for s in('suburb','football') for r in '12']): print(r)
