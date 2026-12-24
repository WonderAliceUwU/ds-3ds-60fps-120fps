"""miss.py n warm..: is a touch of n refreshes seen? For many start moments; also the line where the step reads"""
from prompts import *
C0=C_
def seen(m0,at,n,key):
    m=M(2,4,m0,C0); m.f(0,None,at); m.f(0,keys['Q'],n) if key=='T' else m.f(key,None,n); m.f(0,None,8); return m
n=int(sys.argv[1]); 
for warm in map(int,sys.argv[2:]):
    b=M(2,4,'t1',C0); b.f(0,None,warm); p=f'{S}/o/_miss{n}_{warm}.mln'; b.save(p); r=[]
    D_=[b.r(D+4*F.index(x)) for x in('BEGIN','PEAK')]
    for at in range(12):
        m=seen(p,at,n,'T'); r.append(int(b'QQ' in m.ram.tobytes()))
    print('touch',n,'warm',warm,'begin,peak',D_,r); os.remove(p)
