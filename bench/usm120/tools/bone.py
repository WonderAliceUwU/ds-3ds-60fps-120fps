import sys
src=open('out/al.py').read().split("dumps=list")[0].replace("N=sys.argv[1]","N=sys.argv[1]"); exec(src)
near=list(range(70,92)); dumps=near
def full(j):
    tag,codes,a=j; tag=f'bn{N}{tag}'
    h.host(tag,2.6,'--state-in',h.state(st),'--gkeys',keys,'--gdump',",".join(map(str,near)),codes=codes,arm9=a); o={}
    for d in near:
        p=f'{h.OUT}/{tag}_g{d}.ram'
        if os.path.exists(p): o[d]=np.fromfile(p,'<u4')[:0x100000]; os.remove(p)
    return o
O=full(('o4',None,'4')); X=full(('new','out/new.txt','4'))
lo,hi=(0x28E000//4,0x294000//4)
for d in near:
    if d not in X: continue
    a=min((q for q in O),key=lambda q:(O[q][0x160000//4:0x3C0000//4]!=X[d][0x160000//4:0x3C0000//4]).sum())
    i=np.nonzero(O[a][0x160000//4:0x3C0000//4]!=X[d][0x160000//4:0x3C0000//4])[0]+0x160000//4
    out=i[(i<lo)|(i>=hi)]
    blk=[(q,int((O[q][lo:hi]!=X[d][lo:hi]).sum())) for q in O if abs(q-d)<4]
    print(d,a,len(i),'outside block',len(out),[f'{0x2000000+4*k:X}:{O[a][k]:X}/{X[d][k]:X}' for k in out[:4]],blk)
k=0x28E3FC//4
s=lambda v:int(np.int32(v)); ks=[0x28E7DC//4,0x28EBE8//4,0x292D6C//4]
print('orig',[(q,[s(O[q][k]) for k in ks]) for q in O]); print('new ',[(q,[s(X[q][k]) for k in ks]) for q in X])
