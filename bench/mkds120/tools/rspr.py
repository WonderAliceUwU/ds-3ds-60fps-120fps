# rspr.py routes: sprites of a race's half-way pictures (they keep the numbers of the picture before)
from pic import *; from routes import *
from spr import vis,P,K
from collections import Counter
def go(n):
    st,k,secs=R[n]; p=pic(st,k,secs,os.environ.get("V","120")); s=p["st"]; real=np.r_[s[1:]!=s[:-1],True]; idx=np.nonzero(real)[0]-1; idx=idx[idx>=0]; C=Counter(); big=Counter(); ex=[]; t0=None
    for a,b in zip(idx[:-1],idx[1:]):
        if b-a!=2 or p["now"][b]!=2: continue
        for e in (0,1):
            A,H,B=(p["oam"][i,e].astype(int) for i in (a,b-1,b))
            D={}
            for o in B:
                if vis(o): D.setdefault(K(o),[]).append(P(o))
            for i in range(128):
                if not vis(A[i]): continue
                h,q=P(H[i]) if vis(H[i]) else None,P(A[i]); nx=D.get(K(A[i]),[])
                if h is None: C["gone"]+=1; continue
                if h==q:
                    C["still" if q in nx else "whole" if nx else "last one"]+=1
                    m=[w for w in nx if 0<max(abs(w[0]-q[0]),abs(w[1]-q[1]))<18]
                    if q not in nx and m and max(max(abs(w[0]-q[0]),abs(w[1]-q[1])) for w in m)>1: C["whole, near"]+=1; ex.append((round(float(p["t"][b]),2),"AB"[e],i,q,m[:3],hex(A[i][2])))
                else:
                    ok=[w for w in nx if abs(2*h[0]-q[0]-w[0])<=1 and abs(2*h[1]-q[1]-w[1])<=1]
                    C["half" if ok else "odd"]+=1
                    if ok:
                        w=ok[0]; d=(w[0]-q[0],w[1]-q[1])
                        if max(map(abs,d))>=7: big[("AB"[e],d,"y",q[1],hex(A[i][2]&0x3ff))]+=1
                    else: ex.append(("odd",round(float(p["t"][b]),2),"AB"[e],i,q,h,nx[:3]))
    return n,dict(C),big.most_common(12),ex
if __name__=="__main__":
    with ThreadPoolExecutor(4) as x:
        for q in x.map(go,sys.argv[1:]): print(*map(lambda v:str(v).replace("np.int64(","").replace("), ",", ").replace("))",")"),q[:3])); [print("    ",str(e).replace("np.int64","")) for e in q[3][:int(os.environ.get("N","10"))]]
