from ab import *
c=codefile()
# align by time: the codes run from the state, both 120 Hz pictures are taken; find the shift where most originals appear
def cmpseq(st,seq,arm9=4,warm=10,w0=None):
    m0,a=run(st,seq,arm9,warm=warm if w0 is None else w0); m1,b=run(st,seq,arm9,c,2,warm)
    ka=[key(x) for x in a]; kb=[key(x) for x in b]
    best=max(range(-6,7),key=lambda s:sum(0<=2*i+s<len(kb) and ka[i]==kb[2*i+s] for i in range(len(ka))))
    eq=[0<=2*i+best<len(kb) and ka[i]==kb[2*i+best] for i in range(len(ka))]
    print(f"{st}: shift {best}, equal {sum(eq)}/{len(eq)}; distinct {len(set(ka))} -> {len(set(kb))}; changes/pic {sum(x!=y for x,y in zip(ka,ka[1:]))} -> {sum(x!=y for x,y in zip(kb,kb[1:]))}; A {m1.r(0x023CE014)} turns {m1.r(0x023CE018)}")
    return a,b,best,eq
if __name__=="__main__":
    seq=tap("DOWN",20)+tap("DOWN",20)+tap("DOWN",20)+tap("DOWN",20)+tap("UP",20)+tap("UP",20)
    for w0 in (9,10,11): a,b,s,eq=cmpseq("menu",seq,w0=w0)
