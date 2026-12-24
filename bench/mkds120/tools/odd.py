from p4 import *
import p4
c,tag,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
O,T=run(c,tag,"original",a,b); N,_=run(c,tag,"120",a,b,CODES); X=par(c); D=pair(assign(N,X)); n=0
for s in sorted(D):
    if s-1 not in D: continue
    H,R=D[s]; P=D[s-1][1]; pa={l["e"]:l["ep"] for l in P[4]}
    th=set(map(int,np.unique(H[2]["tex"])))
    for z in np.intersect1d(np.unique(P[2]["tex"]),np.unique(R[2]["tex"])):
        if int(z) not in th:
            f=lambda Q:[(round(float(q["x"])),round(float(q["y"])),round(float(q["w"]),2),int(q["nv"])) for q in Q[2] if q["tex"]==z][:3]
            print("gone",s,hex(int(z)),f(P),f(R)); n+=1
    cnt={}
    for l in R[4]: cnt[l["tx"],l["pid"]]=cnt.get((l["tx"],l["pid"]),0)+1
    for i,l in enumerate(R[4]):
        if cnt[l["tx"],l["pid"]]>1: continue
        r,h=R[3].get(i),H[3].get(i)
        if r is not None and h is None: print("no H",s,l["tx"],"age",l["age"],l["life"],[round(float(v)) for v in xy(r)],"nv",r["nv"],"w",round(float(r["w"]),2)); n+=1
        elif l["age"]==1 and r is not None and whole(h,r) and np.hypot(*(xy(h)-xy(r)))>3: print("new far",s,l["tx"],"ch",l["ch"],np.round(xy(h)),np.round(xy(r)),"emitter",hex(l["e"]),"before",pa.get(l["e"]),"now",l["ep"],"base",l["ba"],"pos",l["pos"]); n+=1
    if n>int(os.environ.get("M","14")): break
