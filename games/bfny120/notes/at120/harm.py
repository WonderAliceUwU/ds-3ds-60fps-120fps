"""harm.py codes seed0 seed1 states... : is the game harder or easier? Damage taken and dealt in 15 s of random play, many seeds.
Three runs of each: the original, the original with the buttons one step later (how much chance alone moves the numbers), the codes."""
from cmpa import *
F=sys.argv[1]; T=[]
def go(A,st,pl):
    m=M('bfny120',2 if A else 1,4,st,F if A else None); q=[]
    for k,t in pl: m.f(k,None,n=2 if A else 1); q.append((m.r(0x02161324),m.r(0x02161330)))
    q=np.array(q,int); d=np.diff(q,axis=0); d[abs(d)>1000]=0
    return -d[:,0][d[:,0]<0].sum(),int((d[:,0]<0).sum()),-d[:,1][d[:,1]<0].sum(),int((d[:,1]<0).sum())
for st in sys.argv[4:]:
    for seed in range(int(sys.argv[2]),int(sys.argv[3])):
        pl=[(k&~8,t) for k,t in chance(seed,900)]
        T.append((go(0,st,pl),go(0,st,[(0,None)]+pl[:-1]),go(1,st,pl))); print(st,seed,*T[-1],flush=True)
T=np.array(T); print('mean per 15 s (damage taken, hits, damage dealt, hits)')
for i,n in enumerate(('original','original, 1 step later','codes')): print(n,T[:,i].mean(0).round(1),'+-',(T[:,i].std(0)/len(T)**.5).round(1))
for i in (1,2): d=T[:,i]-T[:,0]; print('difference to the original',('1 step later','codes')[i-1],d.mean(0).round(1),'+-',(d.std(0)/len(T)**.5).round(1))
