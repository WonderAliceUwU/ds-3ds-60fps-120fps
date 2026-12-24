import sys
exec(open('out/al.py').read().split("dumps=list")[0].replace("N=sys.argv[1]","N=sys.argv[1]"))
near=list(range(20,int(60*(secs-.6)),1))[::1]
def full(j):
    tag,codes,a=j; tag=f'st{N}{tag}'; o={}
    h.host(tag,secs,'--state-in',h.state(st),'--gkeys',keys,'--gdump',",".join(map(str,near)),codes=codes,arm9=a)
    for d in near:
        p=f'{h.OUT}/{tag}_g{d}.ram'
        if os.path.exists(p): o[d]=np.fromfile(p,'<u4')[0x160000//4:0x3C0000//4]; os.remove(p)
    return o
O=full(('o4',None,'4')); K=sorted(O)
for a9 in ('4','2'):
    X=full(('new'+a9,'out/new.txt',a9)); res={}
    for d,x in X.items():
        best=None
        for a in range(d-1,d+3):
            if a in O and a+1 in O:
                n=int(((O[a]!=x)&(O[a+1]!=x)).sum()); best=n if best is None else min(best,n)
        if best is not None: res[d]=best
    v=list(res.values()); print(N,'x'+a9,'dumps',len(v),'zero',v.count(0),'others',{d:n for d,n in res.items() if n},flush=True)
