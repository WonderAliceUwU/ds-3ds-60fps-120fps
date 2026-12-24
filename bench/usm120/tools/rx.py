import sys,random; A=sys.argv[1:]; sys.argv=['x']; sys.path.insert(0,'out'); import exact; from exact import *
def rk(seed,n,xy):
    r=random.Random(seed); k=[]; t=10
    while t<n: d,m=r.choice(["10"]*5+["20","40","80","50","60"]),r.randint(20,150); k.append(f"{t}:{d}:{m}"); t+=m
    t=30
    while t<n:
        m=r.choice([5,6,12,40]); b=r.choice(['2']*4+['1']*4+['800','200','100','400'])
        if xy or b not in('800','400'): k.append(f"{t}:{b}:{m}")
        t+=m+r.randint(4,36)
    return ",".join(k)
def run(a):
    st,seed,xy=a.split(':'); N=a; h.SCENES[N]=(st,0,rk(int(seed),500,int(xy)),0); exact.G0=g0(st); NS=[60,120,180,240,300,360]
    V=[('orig x4',None,'4','1'),('orig x2',None,'2','1'),('old x4','out/old.txt','4','0'),('new x4',os.environ.get('NEW','out/new.txt'),'4','0'),('new x2',os.environ.get('NEW','out/new.txt'),'2','0')]
    js=[(N,n,None,'1','1') for n in NS]+[(N,n,b,x,r) for _,b,x,r in V for n in NS]
    with T(3) as p: R=list(p.map(one,js))
    for i,(t,*_) in enumerate(V,1): print(a,f'{t:8s}',[int((R[q][0x58000:0xF0000]!=R[i*6+q][0x58000:0xF0000]).sum()) for q in range(6)],flush=True)
for a in A: run(a)
