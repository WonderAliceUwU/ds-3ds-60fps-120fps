from tour import *
c=S+"/%s_all.txt"%G if "-k" in sys.argv else codefile(); args=[a for a in sys.argv[1:] if a[0]!="-"]
for n in args:
    st,seq=SC[n]; m0,a=run(st,seq,4,None,1,0); m1,b=run(st,seq,4,c,2,0)
    r=[]
    for s in (0,1):
        ka=[x[s].tobytes() for x in a]; kb=[x[s].tobytes() for x in b]
        sa=set(ka); sb=set(kb)
        # in order: walk the original's distinct pictures in the patch's list with a window
        miss=0; j=0; last=None; shifts=[]
        for i,x in enumerate(ka):
            w=[d for d in range(-14,15) if 0<=2*i+d<len(kb) and kb[2*i+d]==x]
            if w: shifts.append(min(w,key=abs))
            else: miss+=1
        r.append(f"{'upper' if s==0 else 'lower'}: missing {miss}/{len(ka)} ({len(sa-sb)} pics), late max {max(shifts)} min {min(shifts)}, changes {sum(x!=y for x,y in zip(ka,ka[1:]))}->{sum(x!=y for x,y in zip(kb,kb[1:]))}")
    print(n,"|"," | ".join(r),"| A",m1.r(0x023CE014),"T",m1.r(0x023CE018), "refresh",m1.now,flush=True)
