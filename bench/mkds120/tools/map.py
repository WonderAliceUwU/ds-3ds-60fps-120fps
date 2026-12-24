# map.py routes: lower-screen map of a race: registers half way? markers against it?
from pic import *; from routes import *
def go(n):
    st,k,secs=R[n]; p=pic(st,k,secs,"120"); s=p["st"]; real=np.r_[s[1:]!=s[:-1],True]; idx=np.nonzero(real)[0]-(1 if n.startswith("r_") else 0); idx=idx[idx>=0]
    ok=still=bad=0; ex=[]
    for a,b in zip(idx[:-1],idx[1:]):
        if b-a!=2 or p["now"][b]!=2: continue
        u=p["u"][:,1]
        for l in (0,1):
            v=[np.array([u[f][i][l] for f in ("rx","ry","pa","pb","pc","pd")],int) for i in (a,b-1,b)]
            if (v[0]==v[2]).all(): still+=1
            elif (abs(2*v[1]-v[0]-v[2])<=2).all(): ok+=1
            else:
                bad+=1
                if len(ex)<6: ex.append((round(float(p["t"][b]),2),l,[x.tolist() for x in v]))
    return n,"still",still,"half",ok,"whole",bad,ex
with ThreadPoolExecutor(2) as x:
    for q in x.map(go,sys.argv[1:]): print(*q[:7]); [print("   ",e) for e in q[7]]
