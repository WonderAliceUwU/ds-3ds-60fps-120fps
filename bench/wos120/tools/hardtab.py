"""hardtab.py pkl [reference]: per room and set, each version against the original: mean, difference with 95 % interval, and the original's own spread"""
import pickle,sys,numpy as np,collections
A={}
for f in sys.argv[1].split(','): A.update(pickle.load(open(f,'rb')))
VS=[v for v in dict.fromkeys(q[2] for q in A) if v!='o']; VS.sort(key=lambda x:(len(x),x)); rng=np.random.default_rng(1)
ATT=collections.defaultdict(set)
for r in A.values():
    for e in r['ev']:
        if e[1]=='hit' and e[3] and e[3]!='shot': ATT[e[3][0]].add(e[3][1])
def met(r):
    e=r['ev']; n=r['n']/900      # minutes of 1800 steps -> per half minute? steps are 30 a second
    n=r['n']/1800; h=[x for x in e if x[1]=='hit']; o={}
    o['damage/min']=sum(x[2] for x in h)/n; o['hits/min']=len(h)/n
    a=[x for x in e if x[1]=='state' and x[5] in ATT.get(x[3],())]; s=[x for x in e if x[1]=='shot']
    o['attacks/min']=len(a)/n; o['shots/min']=len(s)/n
    m=[x for x in h if x[3]!='shot']; q=[x for x in h if x[3]=='shot']
    o['share hits']=len(m)/len(a) if a else np.nan; o['share shots']=len(q)/len(s) if s else np.nan
    o['first hit']=h[0][0] if h else r['n']; o['gap']=np.mean(np.diff([x[0] for x in h])) if len(h)>2 else np.nan
    o['distance']=r['dist'].mean()
    d=[-x[3] for x in e if x[1]=='ehp' and x[3]<0]; o['enemy dmg/min']=sum(d)/n; o['per blow']=np.mean(d) if d else np.nan
    k=[x[0] for x in e if x[1]=='ehp' and x[4]<=0]; o['first down']=k[0] if k else np.nan
    o['dice/min']=sum(r['dice'].values())/n
    return o
K=['damage/min','hits/min','attacks/min','shots/min','share hits','share shots','first hit','gap','distance','enemy dmg/min','per blow','first down','dice/min']
def cmpr(D,ref,v,m):
    s=sorted(set(ref)&set(D)); a=np.array([ref[i][m] for i in s],float); b=np.array([D[i][m] for i in s],float); return a,b
def main():
    G=collections.defaultdict(dict)
    for (r,s,v,i),x in A.items(): G[r,s,v][i]=met(x)
    rooms=sorted({(r,s) for r,s,_ in G},key=lambda q:(q[1]!='still',q[0])); F_=[]
    for m in K if '-a' in sys.argv else ['damage/min','hits/min','attacks/min','share hits','shots/min','share shots','first hit','distance','enemy dmg/min','per blow','first down']:
        print('##',m)
        for r,s in rooms:
            ref=G[r,s,'o']; a0=np.array([x[m] for x in ref.values()],float); a0=a0[~np.isnan(a0)]
            if not len(a0) or (a0==0).all() and all((np.nan_to_num([x[m] for x in G[r,s,v].values()])==0).all() for v in VS): continue
            t=f"{r:12}{s:6} n{len(a0):3} orig {a0.mean():9.2f} sd {a0.std():8.2f}"
            for v in VS:
                b=np.array([x[m] for x in G[r,s,v].values()],float); b=b[~np.isnan(b)]
                if not len(b): t+=f" | {v}: none"; continue
                bs=rng.choice(b,(2000,len(b))).mean(1)-rng.choice(a0,(2000,len(a0))).mean(1); lo,hi=np.percentile(bs,[2.5,97.5]); d=b.mean()-a0.mean(); out=lo>0 or hi<0
                t+=f" | {v} {b.mean():9.2f} {100*d/a0.mean() if a0.mean() else 0:+6.1f}% [{100*lo/(a0.mean() or 1):+.0f},{100*hi/(a0.mean() or 1):+.0f}]{' <<<' if out else ''}"
            print(t)
main()
