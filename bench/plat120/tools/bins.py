from lk import *
for a in sys.argv[1:]:
    st,ks,secs=(a.split("|")+["",""])[:3]; secs=float(secs or 8); g=keyfn(ks); r=[]
    for cf in ((1,4),(2,4)):
        m=M(*cf,st,S+"/c.txt" if cf[0]==2 else None); b=[[0,0] for _ in range(int(secs)+1)]; l=None
        while m.t<secs:
            m.f(*g(m.t)); s=m.scr()
            if l is not None:
                for e in (0,1): b[int(m.t)][e]+=int((s[e]!=l[e]).any())
            l=s
        r.append(b)
    print(st,ks," ".join("%d-%d/%d-%d"%(x[0],y[0],x[1],y[1]) for x,y in zip(*r)))
