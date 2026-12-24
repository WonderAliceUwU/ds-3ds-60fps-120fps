"""same.py "state:script" ... : the real picture of every step at 120 against the original's at 60; and the steps' RAM.
Half pictures: how many are different from both neighbours, and pixels that are in neither neighbour's place (flash)."""
import sys; from run1 import *
def seq(s,sc):
    for it in sc.split():
        k_,_,c=it.partition("*");t=None;ks=0
        if "," in k_: t=tuple(map(int,k_.split(",")))
        elif k_!="_": ks=k_
        for _ in range(int(c or 1)): yield ks,t
def run(R,A,s,sc,codes,ram=True):
    m=M(R,A,s,codes); m.f(0,None,2 if R==1 else 4); ims=[];rams=[]
    for ks,t in seq(s,sc):
        for i in range(R): m.f(ks,t); ims.append(m.scr())
        if ram: rams.append(m.ram[0x0E0000:0x380000].copy())
    return m,ims,rams
if __name__=="__main__":
    for a in sys.argv[1:]:
        s,_,sc=a.partition(":")
        m,o,ro=run(1,4,s,sc,None); m2,p,rp=run(2,4,s,sc,C_)
        n=len(o); best=None
        for off in range(-3,6):
            for q in(0,1):pass
            ii=[i for i in range(8,n-6) if 0<=2*i+off<len(p)]
            d=[[int((o[i][q]!=p[2*i+off][q]).sum()) for q in(0,1)] for i in ii]
            t=np.array(d); 
            if best is None or t.sum()<best[1].sum(): best=(off,t,ii)
        off,t,ii=best
        print(s,sc,'offset',off,'steps',len(ii),'equal up',(t[:,0]==0).sum(),'low',(t[:,1]==0).sum(),'worst',t.max(0),[ii[j] for j in np.flatnonzero(t.sum(1))[:12]])
