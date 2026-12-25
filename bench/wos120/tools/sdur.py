"""sdur.py pkl: how long each enemy state lasts, and how often, three versions"""
import pickle,sys,collections,numpy as np
A=pickle.load(open(sys.argv[1],'rb')); D=collections.defaultdict(lambda:collections.defaultdict(list)); N=collections.Counter()
for (r,s,v,i),x in A.items():
    L={}; N[v]+=x['n']
    for e in x['ev']:
        if e[1]=='state' and e[3]:
            if e[2] in L and L[e[2]][1] is not None: D[L[e[2]][1]][v].append(e[0]-L[e[2]][0])
            L[e[2]]=(e[0],e[5] if e[2] in L or e[0]>2 else None)
V=sorted(N,key=lambda x:(x!='o',len(x),x))
for s in sorted(D): print(f"state {s:3}",*[f"{v}: {1000*len(D[s][v])/N[v]:5.2f}/k x {np.median(D[s][v] or [0]):6.1f} (mean {np.mean(D[s][v] or [0]):6.1f})" for v in V],sep='  ')
