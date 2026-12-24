import sys;sys.path.insert(0,'out')
import ramcmp as r,os
st,K,secs,steps=sys.argv[1:5]; n=int(sys.argv[5]) if len(sys.argv)>5 else 40
from concurrent.futures import ThreadPoolExecutor as T
with T(2) as p: list(p.map(lambda v:r.run(st,K,secs,steps,'ff',v,'1'),'ox'))
for d in steps.split(','):
    c,out,a,b=r.cmp('ff',d); print(d,c)
    if c>3: print('  ',' '.join(f'{x:X}:{a[(x-0x2000000)//4]:X}>{b[(x-0x2000000)//4]:X}({k})' for x,y,k in out[:n]))
    for v in 'ox': os.remove(f'{r.R}/out/usm/ff{v}_g{d}.ram')
