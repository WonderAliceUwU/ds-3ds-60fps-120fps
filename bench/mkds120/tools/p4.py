# p4.py course tag a b [codes..]: particles of the in-between picture against the real ones
from pc import *
def par(c):
    m=np.fromfile(f"{S}pt_{c}_000.1.ram","u1"); W=lambda a:int(np.frombuffer(m[a&0x3FFFFF:][:4].tobytes(),"<u4")[0]); X={}
    k=0
    for s in PS:
        q=W(s)
        if not q: continue
        b=W(q+0x2C)
        for i in range(W(q+0x30)>>16):
            e=b+20*i;u=W(e+12); X[k,i]=W(e+4)>>3|(u&15)<<26|(u>>4&15)<<20|(u>>8&15)<<23|(u>>12&3)<<16|(u>>14&3)<<18|(u>>16&1)<<29|0x40000000
        k+=1
    return X
def assign(O,X):
    """[(t, step, picture's polygons, {particle index: polygon}, list)] : each picture with the list it was drawn from"""
    out=[]
    for i,(t,s,p,q,L) in enumerate(O):
        best=None
        for j in(i-1,i-2,i,i-3):
            if j<0: continue
            C=O[j][4]; m={}; u=set()
            for n,l in enumerate(C):
                for z in range(len(q)):
                    if z in u: continue
                    if int(q["tex"][z])==X[l["k"],l["tx"]] and (int(q["attr"][z])>>24&63)==l["pid"]: m[n]=q[z]; u.add(z); break
            sc=len(m)-3*(len(q)-len(u))
            if best is None or sc>best[0]: best=(sc,j,m,len(q)-len(u))
        if best: out.append((t,O[best[1]][1],p,best[2],O[best[1]][4],best[3]))
    return out
def pair(R):
    """step -> (in-between, real) for a 120 run: the two pictures drawn from the same step"""
    d={}
    for x in R: d.setdefault(x[1],[]).append(x)
    return {s:v for s,v in d.items() if len(v)==2}
xy=lambda z:np.array([z["x"],z["y"]]); whole=lambda *Z:all(z["nv"]==4 and (z["s"],z["t"])==(Z[0]["s"],Z[0]["t"]) and min(z["x0"],z["x1"],z["x2"]/16,z["y0"],z["y1"],z["y2"]/16)>0 and max(z["x0"],z["x1"],z["x2"]/16)<256 and max(z["y0"],z["y1"],z["y2"]/16)<192 for z in Z)
size=lambda z:np.hypot(z["x0"]-z["x2"]/16,z["y0"]-z["y2"]/16)
def go(j):
    c,tag,a,b,codes=j; O,T=run(c,tag,"original",a,b); X=par(c); O=assign(O,X); od={x[1]:x for x in O}
    N,_=run(c,tag,"120",a,b,codes); n0=assign(N,X); D=pair(n0); st={}; ex=[]
    def add(k,v): st.setdefault(k,[]).append(v)
    for s in sorted(D):
        if s-1 not in D or s not in od: continue
        H,R=D[s]; Pv=D[s-1][1]; o=od[s]; add("steps",1); add("unmatched",H[5]+R[5]); add("polys",len(R[3]))
        for w,i in(("in-between",H),("real",R)): add("polygons "+w,len(i[2]))
        th=set(map(int,np.unique(H[2]["tex"]))); add("tex gone in-between",sum(int(z) not in th for z in np.intersect1d(np.unique(Pv[2]["tex"]),np.unique(R[2]["tex"]))))
        pa={l["a"]:(n,l) for n,l in enumerate(Pv[4])}
        add("real=orig",len(R[3])==len(o[3]) and all(n in o[3] and abs(xy(R[3][n])-xy(o[3][n])).max()<.07 for n in R[3]))
        cnt={}
        for l in R[4]: cnt[l["tx"],l["pid"]]=cnt.get((l["tx"],l["pid"]),0)+1
        for l in Pv[4]: cnt[l["tx"],l["pid"],0]=cnt.get((l["tx"],l["pid"],0),0)+1
        twice={l["a"] for l in Pv[4] if cnt[l["tx"],l["pid"],0]>1}
        for n,l in enumerate(R[4]):
            if cnt[l["tx"],l["pid"]]>1 or l["a"] in twice: add("not told apart",1); continue
            r,h=R[3].get(n),H[3].get(n); kid=(l["k"],l["tx"],l["um"])
            if r is None and h is None: continue
            new=l["age"]==1; g="new " if new else "old "
            if h is None or r is None: add(g+("no H" if h is None else "only H"),1); ex.append((s,g,"noH" if h is None else "noR",l["tx"],l["age"],[round(float(v)) for v in xy(r if h is None else h)])); continue
            if not whole(h,r): add("cut by the edge",1); continue
            for f,x,y in(("alpha",int(h["attr"])>>16&31,int(r["attr"])>>16&31),("pal",h["pal"],r["pal"]),("st",(h["s"],h["t"]),(r["s"],r["t"])),("color",(h["r"],h["g"],h["b"]),(r["r"],r["g"],r["b"]))):
                if x!=y: add(g+"dif "+f,1)
            add(g+"size H/R",size(h)/max(size(r),.1)); m=pa.get(l["a"]); p=Pv[3].get(m[0]) if m else None
            if m and m[1]["age"]+1==l["age"] and p is not None and whole(h,p):
                e=np.hypot(*(xy(h)-(xy(p)+xy(r))/2)); add("mid err",e); add("size off mid",abs(size(h)-(size(p)+size(r))/2)); add("move",np.hypot(*(xy(r)-xy(p))))
                add(f"  tex{l['tx']} um{l['um']} mid",e)
                if e>4: ex.append((s,"mid",round(float(e),1),kid,l["age"],l["life"],[round(float(v)) for v in xy(p)],[round(float(v)) for v in xy(h)],[round(float(v)) for v in xy(r)]))
            elif new: add("new |H-R|",np.hypot(*(xy(h)-xy(r)))); add(f"  tex{l['tx']} um{l['um']} new",np.hypot(*(xy(h)-xy(r)))); add("new d",xy(h)-xy(r))
            else: add("other |H-R|",np.hypot(*(xy(h)-xy(r))))
    o=[f"{c}{tag} {os.path.basename(codes)}"]
    for k,v in st.items():
        v=np.array(v,float)
        o.append(f"  {k}: "+(f"n={len(v)} mean {v.mean(0).round(2)} p95 {np.percentile(v,95,axis=0).round(2)} max {v.max(0).round(2)}" if v.dtype==float and k not in("steps","polys","tex gone in-between","unmatched","not told apart","cut by the edge") and not "dif" in k and not "no H" in k and not "only" in k else f"{v.sum():.0f}"))
    return "\n".join(o),ex
if __name__=="__main__":
    a,b=map(float,sys.argv[3:5])
    for cd in sys.argv[5:] or [CODES]:
        x,ex=go((sys.argv[1],sys.argv[2],a,b,cd)); print(x); print(*ex[:int(os.environ.get("EX","12"))],sep="\n")
