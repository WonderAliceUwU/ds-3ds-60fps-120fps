from ab import *
c=codefile()
for st,q in (("title",[(0,None,300)]),):
    m0,a=run(st,q); m1,b=run(st,q,4,c,2)
    for s in(0,1):
        ka=[x[s].tobytes() for x in a]; kb=[x[s].tobytes() for x in b]
        print(st,s,"orig in 120:",sum(x in set(kb) for x in ka),"/",len(ka),"changes",sum(x!=y for x,y in zip(ka,ka[1:])),sum(x!=y for x,y in zip(kb,kb[1:])))
    exec_on(0x02047964,0x02047970,0x02048AD0,0x02047990); m0.f(n=2)
    for e in m0.events(): print(hex(int(e['pc'])),hex(int(e['lr'])),e['line'],hex(e['r0']))
    print([hex(x) if isinstance(x,int) else x for x in m0.st(0x02fe3000,1)])
