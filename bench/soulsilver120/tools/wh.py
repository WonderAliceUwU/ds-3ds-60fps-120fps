"""what changes: boxes in the original per change"""
from lk import *
R=[]
for a in sys.argv[1:]:
    st,ks,t0,e=a.split("|"); t0=float(t0); e=int(e); g=keyfn(ks); m=M(1,4,st); l=None; r=[]
    while m.t<t0+.4:
        m.f(*g(m.t)); s=m.scr()
        if m.t>t0 and l is not None and (s[e]!=l[e]).any():
            y,x=np.nonzero(s[e]!=l[e]); r.append((round(m.t-t0,2),int(x.min()),int(y.min()),int(x.max()),int(y.max()),len(x)))
            if len(r) in(3,4,5): R.append(np.stack([s[e],np.where(s[e]!=l[e],0xffffff,0).astype("u4")]))
        l=s
    print(a,r[:9])
sheet(R,"o/wh.png",9)
