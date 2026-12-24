# g7.py course[+tag] a b [codes]: how far the in-between picture of the player's model is from half way between its neighbours, and how much it moves from picture to picture
from geom import *
KART=lambda p:p[(p["w"]<float(os.environ.get("WMAX","6")))&(abs(p["x"]-128)<90)]
def go(job):
    c,tag,a,b,codes=job
    st=state(c if c in list(MODES)+["ghost","replay"] else "gp "+c)
    r=geom(c+tag+str(codes)[-6:-4],st,f"{S}keys_{c}{tag}.txt","120",a,b,codes=codes)
    i0=next(i for i in range(len(r)-1) if r[i][1]!=r[i+1][1])+1; D={}
    for i in range(i0+1,len(r)-1,1):
        A,M,N=(KART(r[k][2]) for k in(i-1,i,i+1))
        # which picture is the in-between one: the two of a step differ by parity
        par=(i-i0)%2
        for tx in np.unique(M["tex"]):
            a_,m_,n_=(x[x["tex"]==tx] for x in(A,M,N))
            if not(len(a_)==len(m_)==len(n_)) or not(np.array_equal(a_["nv"],m_["nv"]) and np.array_equal(m_["nv"],n_["nv"])): continue
            D.setdefault(int(tx),[]).append((par,r[i][1],*[m_[k].mean()-(a_[k].mean()+n_[k].mean())/2 for k in "xy"],*[n_[k].mean()-a_[k].mean() for k in "xy"],len(m_)))
    out=[]
    for tx,g in D.items():
        g=np.array(g)
        if len(g)<200: continue
        e=np.hypot(g[:,2],g[:,3]); out.append(f"   {tx:08X} n={g[:,6].mean():3.0f} seen {len(g):4d}: off the middle mean {e.mean():.3f} p99 {np.percentile(e,99):.2f} max {e.max():.2f} px (step {int(g[e.argmax(),1])}); moves a step {np.hypot(g[:,4],g[:,5]).mean():.2f}")
    return f"{c}{tag} {codes and os.path.basename(codes)}\n"+"\n".join(out)
if __name__=="__main__":
    a,b=map(float,sys.argv[2:4]); cs=sys.argv[4:] or [S+"v1_published.txt",None]
    jobs=[(x.split("+")[0],"_"+x.split("+")[1] if "+" in x else "",a,b,c) for x in sys.argv[1].split(",") for c in cs]
    for x in each(go,jobs,int(os.environ.get("J","2"))): print(x)
