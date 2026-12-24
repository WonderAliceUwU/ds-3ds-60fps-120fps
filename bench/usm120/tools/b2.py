import sys; sys.path.insert(0,'out'); from io_ import *
from concurrent.futures import ThreadPoolExecutor as T
J={'lev':('slots',14,'0.5:1:.2,3:10:.15,4.5:20:.15,6:20:.15,7.5:40:.15,9:1:.15,11:1:.2'),
 'pau':('suburb',12,'1:8:.15,2.5:80:.15,3.5:80:.15,4.5:1:.15,6:80:.15,7:2:.15,8.5:2:.15,10:8:.15'),
 'foo':('slots',16,h.STATES['football'][2]),
 'opt':(None,30,'6:8:0.2,9:8:0.2,12:1:0.2,14:1:0.2,16:1:0.2,19.5:80:.15,20.2:80:.15,21:1:.2,23:80:.15,24:80:.15,25:10:.15,26:1:.15,28:2:.15')}
def go(n):
    s,sec,k=J[n]; t0=18 if n=='opt' else 0
    return n,rec(n,sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,io0=t0,shots=np.arange(t0+.3,sec,(sec-t0)/24))
with T(3) as p:
    for n,d in p.map(go,J): print('#####',n); sheet(n,f'out/usm/m_{n}.png',12,.45); summary(d)
