from shake import *
import sys
for n in sys.argv[1:]:
    st,seq=SC[n]; m=M(2,4,st,S+"/%s_all.txt"%G); P=[]
    for k_,t,s in seq:
        for _ in range(2*s): m.f(k_,t); P.append(pic(m))
    best=None
    for par in(0,1):
        o=collections.defaultdict(list); ok=0
        for j in range(par,len(P)-2,2):
            A,B,Z=P[j],P[j+1],P[j+2]
            for k_ in A:
                if k_ in B and k_ in Z:
                    n_=(512,512) if k_[1]=='b' else (512,256); d=tuple(w(Z[k_][x]-A[k_][x],n_[x]) for x in(0,1)); h=tuple(w(B[k_][x]-A[k_][x],n_[x]) for x in(0,1))
                    if max(map(abs,d))<2: continue
                    if all(abs(2*h[x]-d[x])<=1 for x in(0,1)): ok+=1
                    else: o[(k_[0],k_[1],d,h)].append((j,k_[2]))
        if best is None or ok>best[0]: best=(ok,o)
    print(G,n,"half",best[0]); 
    for k_,v in sorted(best[1].items(),key=lambda z:-len(z[1]))[:9]: print("   ",k_,len(v),v[:4])
