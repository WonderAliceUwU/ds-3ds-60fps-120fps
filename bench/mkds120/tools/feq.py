# does the fly-over end in the same game state? camera log by step
from pg import *; from path import rec,vec
import sys
def go(v):
    f=S+f"feq{v}{os.getpid()}.log".replace(" ",""); t=host(v,float(os.environ.get("SECS","9")),"--state-in",S+os.environ.get("ST","m_fly.mln"),"--log",f,"--ranges","*217AA34+4:4,*217ACF8+0:2d40,*21755FC+0:4b0,*217AC98+0:270,*217AC84+0:270,*217AA68+0:270",binary=GH,env=ENV)
    r=rec(f,[4,0x2d40,0x4b0,0x270,0x270,0x270]); return t,[vec(r["r%d"%i]) for i in range(6)]
from path import FAST as GH,ENV
with ThreadPoolExecutor(2) as x: (ta,a),(tb,b)=x.map(go,os.environ.get("PAIR","original|120").split("|"))
def first(x): u,i=np.unique(x[0][:,0][::-1],return_index=True); return u,[y[::-1][i] for y in x[1:]]
ua,A=first(a); ub,B=first(b); c,i,j=np.intersect1d(ua,ub,return_indices=True); print(len(ua),len(ub),len(c),rates(tb))
for n,X,Y in zip(("karts","race","upcam","lowcam","racecam"),A,B):
    D=X[i]!=Y[j]; bad=np.nonzero(D.any(1))[0]; print(n,len(bad), c[bad[:3]] if len(bad) else "", [hex(4*q) for q in np.nonzero(D.any(0))[0][:14]])
    if len(bad): print("   last",c[bad[-1]],"of",c[-1],"values",[(int(c[k]),X[i[k]][np.nonzero(D[k])[0]][:4].tolist(),Y[j[k]][np.nonzero(D[k])[0]][:4].tolist()) for k in (bad[0],bad[-1])])
