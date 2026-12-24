import sys; sys.path.insert(0,'games/usm120/notes'); sys.path.insert(0,'out'); from io_ import *
from b2j import J
import lzma
D=[]
def dump(tag,secs,*a):
    h.host(tag,secs,*a,'--dump',f'{secs*.4},{secs-.1}')
    for f in glob.glob(f'{h.OUT}/{tag}_*.ram'): D.append(np.fromfile(f,'<u4')[:0x100000]); os.remove(f)
for s in ('slots','levels','chinatown','park','suburb','football'): dump('fr'+s,3,'--state-in',h.state(s),'--keys',h.random_keys(3,3))
s,_,k=J['pau']; dump('frp',11,'--state-in',h.state(s),'--keys',k)
dump('frb',30,'--keys',J['opt'][2])
D=np.array(D); c=(D==D[0]).all(0)&(D[0]==0); i=np.nonzero(np.diff(np.r_[0,c.astype(int),0]))[0].reshape(-1,2)
for a,b in sorted(i,key=lambda q:q[0]-q[1])[:14]: print(f'{0x2000000+4*a:X}-{0x2000000+4*b:X} {4*(b-a)}')
