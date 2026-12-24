import sys;sys.path.insert(0,'out')
import ramcmp as r,numpy as np,os
from concurrent.futures import ThreadPoolExecutor as T
st,K,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); D=list(range(a,b))
with T(2) as p: list(p.map(lambda v:r.run(st,K,str(b/60+.6),','.join(map(str,D)),'og'+st,v,'4'),'ox'))
rd=lambda v,d:np.fromfile(f'out/usm/og{st}{v}_g{d}.ram','<u4')[0x160000//4:0x3c0000//4]
O={d:rd('o',d) for d in D}
print(st,[(d,min((int((O[e]!=x).sum()),e-d) for e in O if abs(e-d)<3)) for d in D for x in [rd('x',d)]])
for v in 'ox':
    for d in D: os.remove(f'out/usm/og{st}{v}_g{d}.ram')
