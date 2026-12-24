# rival.py course secs [version..]: distance and speed of every kart, and against the first version: for each step the best of its samples (one can fall while averaged values are in memory)
from geom import *; from path import rec,vec
c=sys.argv[1]; secs=float(sys.argv[2]); vs=sys.argv[3:] or ["original","120"]
def go(v):
    lf=f"{S}rv_{c}_{v.replace(' ','').replace(',','')}.log"
    out=host(v,secs,"--state-in",state(c if c in list(MODES)+["ghost","replay"] else "gp "+c),"--keysfile",f"{S}keys_{c}.txt","--log",lf,"--ranges","*217AA34+4:4,"+",".join(f"*217ACF8+{k*0x5a8+0x80:x}:c" for k in range(8))+",*21755FC+0:4b0",binary=GH,env=ENV)
    r=rec(lf,[4]+[12]*8+[0x4b0]); os.remove(lf); return v,out,r["t"],vec(r["r0"])[:,0],np.stack([vec(r[f"r{k+1}"])/4096. for k in range(8)],1),vec(r["r9"])
R=each(go,vs,2); v,out,t,st,P,Q=R[0]
u,i=np.unique(st[::-1],return_index=True); i=len(st)-1-i; ref={s:(P[k],Q[k]) for s,k in zip(u,i)}
D=np.linalg.norm(np.diff(P[i],axis=0),axis=2); D=np.where(D>40,0,D)
print(f"{c}: distance {D.sum(0).round().astype(int).tolist()}, mean speed a step {np.array([x[x>0.05].mean() for x in D.T]).round(2).tolist()}")
for v,out,t,s2,P2,Q2 in R:
    pos={};words={}
    for k,s in enumerate(s2):
        if s not in ref: continue
        e=abs(P2[k]-ref[s][0]).max(1); pos[s]=np.minimum(pos.get(s,e),e)
        w=Q2[k]!=ref[s][1]; words[s]=words.get(s,w)&w
    n=len(np.unique(s2)); W=np.array(list(words.values())); E=np.array(list(pos.values()))
    print(f"  {v}: steps a second {n/(t[-1]-t[0]):.2f}; {rates(out)[0]} img/s, {rates(out)[1]}% at 120; {len(pos)} steps compared: karts off by at most {E.max():.4f}, in {int((E>0).any(1).sum())} steps; race status words that differ {[hex(4*j) for j in np.nonzero(W.any(0))[0]]} in {int(W.any(1).sum())} steps")
