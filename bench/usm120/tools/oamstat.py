import sys; sys.path.insert(0,'out'); from io_ import *
from b2j import J
from concurrent.futures import ThreadPoolExecutor as T
def xy(e): 
    x=(e[...,0]>>16&511).astype(int); y=(e[...,0]&255).astype(int); return np.where(x>255,x-512,x),np.where(y>191,y-256,y)
def go(n):
    s,sec,k=J[n]; t0=5 if n=='opt' else 0
    return n,rec('os'+n,sec,*(['--state-in',h.state(s)] if s else []),'--keys',k,io0=t0,arm9='2')
with T(3) as p:
  for n,d in p.map(go,J):
    print('####',n)
    ch=np.nonzero((d['oam'][1:]!=d['oam'][:-1]).any((1,2)))[0]
    lastt=-9
    for i in ch:
        a,b=d['oam'][i],d['oam'][i+1]
        o=[]
        for s in (0,1):
            A,B=a[s*128:s*128+128],b[s*128:s*128+128]; 
            on=lambda e:~(((e[:,0]>>8&3)==2)|((e[:,0]&255)==192))
            na,nb=on(A).sum(),on(B).sum(); m=on(A)&on(B)
            same=(A[:,1]==B[:,1])&((A[:,0]&0xC000FF00)==(B[:,0]&0xC000FF00))
            ax,ay=xy(A);bx,by=xy(B); dx,dy=bx-ax,by-ay
            mv=m&same&((dx!=0)|(dy!=0)); 
            from collections import Counter
            o.append(f"{na}/{nb} dif{(m&~same).sum()} mv"+str([f'{c}x{v[0]},{v[1]}' for v,c in Counter(zip(dx[mv],dy[mv])).most_common(3)]))
        t=d['t'][i+1]/1e6
        key=tuple(o)
        if t-lastt>.24: print(f'{t:6.2f}',' || '.join(o)); lastt=t
