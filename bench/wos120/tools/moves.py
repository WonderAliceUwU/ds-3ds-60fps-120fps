"""moves.py pkl : per room and set: which attacks the enemies choose (share of each), how far that is from the original against chance
(shuffled runs), and the wait of one enemy between two attacks"""
import pickle,sys,collections,numpy as np
A=pickle.load(open(sys.argv[1],'rb')); rng=np.random.default_rng(1); ATT=collections.defaultdict(set); VS=[v for v in dict.fromkeys(q[2] for q in A) if v!='o']; VS.sort(key=lambda x:(len(x),x))
for r in A.values():
    for e in r['ev']:
        if e[1]=='hit' and e[3] and e[3]!='shot': ATT[e[3][0]].add(e[3][1])
def one(r):
    c=collections.Counter(); last={}; g=[]
    for x in r['ev']:
        if x[1]=='state' and x[5] in ATT.get(x[3],()):
            c[x[3],x[5]]+=1
            if x[2] in last: g.append(x[0]-last[x[2]])
            last[x[2]]=x[0]
        elif x[1]=='shot': c['shot',0]+=1
    return c,np.mean(g) if g else np.nan
Q=collections.defaultdict(list)
for (r,s,v,i),x in sorted(A.items(),key=str): Q[r,s,v].append(one(x))
def share(M): t=M.sum(0); return t/max(1,t.sum())
for r,s in sorted({k[:2] for k in Q},key=lambda q:(q[1]!='still',q[0])):
    ks=sorted({k for v in ['o']+VS for c,_ in Q[r,s,v] for k in c},key=str)
    if not ks: continue
    M={v:np.array([[c[k] for k in ks] for c,_ in Q[r,s,v]],float) for v in ['o']+VS}; t=f"{r:11}{s:6}"
    for v in VS:
        d=abs(share(M['o'])-share(M[v])).sum()/2; al=np.concatenate([M['o'],M[v]]); n=len(M['o']); z=[]
        for _ in range(2000): p=rng.permutation(len(al)); z.append(abs(share(al[p[:n]])-share(al[p[n:]])).sum()/2)
        t+=f" | {v} moves differ {100*d:4.1f}% (chance {100*np.mean(z):4.1f}, p {np.mean(np.array(z)>=d):.2f})"
    a=np.array([g for _,g in Q[r,s,'o']]); a=a[~np.isnan(a)]
    if len(a)>4:
        t+=f" | wait orig {a.mean():5.1f} sd {a.std():4.1f}"
        for v in VS:
            b=np.array([g for _,g in Q[r,s,v]]); b=b[~np.isnan(b)]
            if len(b)>1: bs=rng.choice(b,(2000,len(b))).mean(1)-rng.choice(a,(2000,len(a))).mean(1); lo,hi=np.percentile(bs,[2.5,97.5]); t+=f" {v} {b.mean():5.1f}{'<<<' if lo>0 or hi<0 else ''}"
    print(t)
    if '-d' in sys.argv:
        for j,k in enumerate(ks): print('     ',k,*[f"{v} {100*share(M[v])[j]:.0f}%" for v in ['o']+VS])
