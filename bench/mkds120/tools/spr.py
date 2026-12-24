# spr.py routes: every sprite of every half-way picture: still, half way, or whole though its neighbours move
from pic import *; from routes import *
from collections import Counter
V=os.environ.get("V","120")
def vis(o): return ((o[0]>>8)&3)!=2 and (o[0]&255)!=192
def P(o): x=o[1]&511; y=o[0]&255; return (x-512 if x>=256 else x, y-256 if y>192 else y)
def K(o): return (o[0]&0xfd00,o[1]&(0xc000 if o[0]&0x100 else 0xfe00),o[2])
def spr(n):
    st,k,secs=R[n]; p=pic(st,k,secs,V); s=p["st"]; real=np.r_[s[1:]!=s[:-1],True]; idx=np.nonzero(real)[0]-(1 if n.startswith("r_") else 0); idx=idx[idx>=0]; C=Counter(); ex=[]; busy=Counter()
    for a,b in zip(idx[:-1],idx[1:]):
        if b-a!=2 or p["now"][b]!=2: continue
        for e in (0,1):
            A,H,B=(p["oam"][i,e].astype(int) for i in (a,b-1,b))
            if np.array_equal(A,B): continue
            D={}
            for o in A:
                if vis(o): D.setdefault(K(o),[]).append(P(o))
            mv=[(P(B[i])[0]-P(H[i])[0],P(B[i])[1]-P(H[i])[1]) for i in range(128) if vis(B[i])]
            m=Counter(x for x in mv if x!=(0,0)); 
            for i in range(128):
                if not vis(B[i]): continue
                h,q=P(H[i]),P(B[i]); prev=D.get(K(B[i]),[])
                if h!=q:
                    ok=any(abs(2*h[0]-q[0]-w[0])<=1 and abs(2*h[1]-q[1]-w[1])<=1 for w in prev)
                    C["half" if ok else "half, new at the edge" if min(q[0]-(h[0]-q[0]),0)<0 or 1 and not any(1 for w in prev if abs(w[0]-q[0])+abs(w[1]-q[1])<60) else "half, odd"]+=1
                    if ok: busy[round(float(p["t"][b]),1)]+=1
                    elif len(ex)<8: ex.append((round(float(p["t"][b]),2),"AB"[e],i,h,q,prev[:4]))
                elif q in prev: C["still"]+=1
                else:
                    near=[w for w in prev if abs(w[0]-q[0])<=64 and abs(w[1]-q[1])<=64]
                    C["whole, moved" if near else "whole, new"]+=1
                    if near and len(ex)<30: ex.append(("W",round(float(p["t"][b]),2),"AB"[e],i,q,near[:3],"others",m.most_common(1)))
    return n,dict(C),"busy",busy.most_common(4),ex
if __name__=="__main__":
    with ThreadPoolExecutor(4) as x:
        for q in x.map(spr,sys.argv[1:]): print(*q[:4]); [print("    ",*e) for e in q[4][:int(os.environ.get("N","10"))]]
