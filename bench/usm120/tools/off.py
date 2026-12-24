import sys;sys.path.insert(0,'out')
import ramcmp as r,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as T
st,K,B=sys.argv[1],sys.argv[2],[int(v) for v in sys.argv[3].split(',')]
D=sorted({b+i for b in B for i in(-2,-1,0,1,2)}); s=','.join(map(str,D))
with T(2) as p: list(p.map(lambda v:r.run(st,K,str(max(D)/60+.6),s,'of'+st,v,'4'),'ox'))
rd=lambda v,d:np.fromfile(f'out/usm/of{st}{v}_g{d}.ram','<u4')[:0x100000]
for b in B:
    x=rd('x',b); L=[]
    for i in(-2,-1,0,1,2):
        o=rd('o',b+i); n=np.nonzero(o!=x)[0]*4+0x2000000; h=n[(n>=0x2160000)&(n<0x23c0000)]; L.append((i,len(n),len(h)))
    print('step',b,'(offset, words that differ, in the heap)',L)
for v in 'ox':
    for d in D: os.remove(f'out/usm/of{st}{v}_g{d}.ram')
