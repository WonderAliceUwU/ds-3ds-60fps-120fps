# cmp.py [opts] course.. : same keys, original against the 120 codes (fast host): every step of every kart, then all of RAM at the end
import re,sys,os,numpy as np,time,subprocess
sys.path.insert(0,"games/mkds120/notes"); sys.path.insert(0,"<temp>")
from scenes import *
from path import rec,vec,FAST,ENV,S
DRV=8*0x5a8
R=f"*217AA34+4:4,*217ACF8+0:{DRV:x},*21755FC+0:4b0,*217AA68+0:270"
N=lambda v: re.sub(r"[ ,]","",v)
def go(c):
    c,tag=(c.split('+')+[''])[:2]; tag='_'+tag if tag else ''
    secs=float(os.environ.get("SECS","60")); st=state(c if c in list(MODES)+["ghost","replay"] else "gp "+c); d={}
    def run(v):
        lf=f"{S}c_{c}{tag}_{os.getpid()}{N(v)}.log"
        t=host(v,secs,"--state-in",st,"--keysfile",f"{S}keys_{c}{tag}.txt","--log",lf,"--ranges",R,"--dump",f"{secs-.1+.001:.4f}","--out",f"{S}c_{c}{tag}_{os.getpid()}{N(v)}",binary=FAST,env=ENV)
        r=rec(lf,[4,DRV,0x4b0,0x270]); os.remove(lf); return rates(t),vec(r["r0"])[:,0],vec(r["r1"]),vec(r["r2"]),vec(r["r3"])
    VA,VB=os.environ.get("PAIR","original|120").split("|"); a=run(VA); b=run(VB)
    def first(x): u,i=np.unique(x[1][::-1],return_index=True); return u,[y[::-1][i] for y in x[2:]]
    ua,A=first(a); ub,B=first(b); com,ia,ib=np.intersect1d(ua,ub,return_indices=True)
    skip=np.zeros(DRV//4,bool)
    for k in range(8):
        for o in list(range(0,0x44,4))+[0x144,0x148,0x14c]: skip[(k*0x5a8+o)//4]=True
    res=[]
    for n,X,Y,m in (("karts",A[0],B[0],~skip),("race status",A[1],B[1],None),("camera",A[2],B[2],None)):
        D=X[ia]!=Y[ib]; D=D[:,m] if m is not None else D
        bad=np.nonzero(D.any(1))[0]
        if len(bad):
            w=np.nonzero((X[ia]!=Y[ib])[bad[0]] & (m if m is not None else True))[0]; ws=[(f"{x//(0x5a8//4)}+{x%(0x5a8//4)*4:X}" if n=="karts" else f"{x*4:X}") for x in w[:6]]
        res.append(f"{n}: "+(f"{len(bad)} differ, first at step {com[bad[0]]} {ws}" if len(bad) else "equal"))
    print(f"{c+tag:20} steps {len(ua)}/{len(ub)} compared {len(com)}; img/s {a[0][0]:.1f}->{b[0][0]:.1f} at120 {b[0][1]}%; "+"; ".join(res),flush=True)
if __name__=="__main__":
    t=time.time(); each(go,sys.argv[1:],int(os.environ.get("J","2"))); print(round(time.time()-t),"s")
