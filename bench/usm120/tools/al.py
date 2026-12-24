import sys; sys.path.insert(0,'out'); from lat import *
N=sys.argv[1]; st,secs,keys,*_=h.SCENES[N]; dumps=list(range(20,240,20)); near=sorted({d+e for d in dumps for e in (0,1,2)})
def g(j):
    tag,codes,a=j; tag=f'al{N}{tag}'
    h.host(tag,4.3,'--state-in',h.state(st),'--gkeys',keys,'--gdump',",".join(map(str,near)),codes=codes,arm9=a)
    o={}
    for d in near:
        p=f'{h.OUT}/{tag}_g{d}.ram'
        if os.path.exists(p): o[d]=np.fromfile(p,'<u4')[0x160000//4:0x3C0000//4]; os.remove(p)
    return o
js=[('o','' or None,'1'),('old','out/old.txt','4'),('new','out/new.txt','4')]
with T(4) as p: R=list(p.map(g,js))
for (t,_,_),r in list(zip(js,R))[1:]:
    print(N,f'{t:7s}',[min(int((R[0][a]!=r[b]).sum()) for a in (d,d+1,d+2) if a in R[0] for b in (d,d+1,d+2) if b in r) for d in dumps])
np.save(f'{h.OUT}/al_{N}.npy',np.array([R[0][160],R[0][161],R[3][160],R[3][161]]))
