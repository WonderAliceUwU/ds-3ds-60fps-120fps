"""harm.py codes out seed0 seed1 states... : is the game harder or easier? Damage taken and dealt in 15 s of random play, many seeds, original and codes.
harm.py sum files... : mean difference and its error, by state and in all. Several can run at the same time, one out file each.
codes = early: the original again, with the buttons one step sooner: how much chance alone moves the numbers."""
from cmpa import *
import json,re
def go(F,st,pl):
    if F=='early': F,pl=None,pl[1:]+pl[-1:]
    m=M('bfny120',2 if F else 1,2 if F else 1,st,F); q=[]
    for k,t in pl: m.f(k,None,n=2 if F else 1); q.append((m.r(0x02161324),m.r(0x02161330)))
    d=np.diff(np.array(q,int),axis=0); d[abs(d)>1000]=0
    return [int(x) for c in (0,1) for x in (-d[:,c][d[:,c]<0].sum(),(d[:,c]<0).sum())]
if sys.argv[1]=='sum':
    R=[json.loads(x) for f in sys.argv[2:] for x in open(f)]
    for st in sorted({r[0] for r in R})+['all']:
        a=np.array([r[2:] for r in R if st in (r[0],'all')]); d=a[:,1]-a[:,0]
        print(f'{st} n={len(a)} | original',a[:,0].mean(0).round(1),'codes',a[:,1].mean(0).round(1),'| difference',d.mean(0).round(1),'+-',(d.std(0,ddof=1)/len(a)**.5).round(1))
    print('damage taken, hits, damage dealt, hits: mean per 15 s')
else:
    F,out,a,b=sys.argv[1:5]; d=os.path.dirname(out) or '.'         # the original's runs of other files are used again
    old={tuple(r[:2]):r[2] for f in os.listdir(d) if re.fullmatch(r'h\d+\.txt',f) for r in map(json.loads,open(os.path.join(d,f)))}
    for seed in range(int(a),int(b)):
        for st in sys.argv[5:]:
            pl=[(k&~8,t) for k,t in chance(seed,900)]
            open(out,'a').write(json.dumps([st,seed,old.get((st,seed)) or go(None,st,pl),go(F,st,pl)])+'\n')
