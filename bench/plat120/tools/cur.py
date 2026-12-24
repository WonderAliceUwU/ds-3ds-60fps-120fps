"""curtain: number of black lines at the bottom of each screen per picture"""
from lk import *
st,ks,t0,t1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); g=keyfn(ks)
for cf in ((1,4),(2,4)):
    m=M(*cf,st,S+"/c.txt" if cf[0]==2 else None); R=[]
    while m.t<t1:
        m.f(*g(m.t))
        if m.t>=t0: s=m.scr()&0xffffff; R.append(tuple(int((s[e]!=0).any(1).sum()) for e in(0,1)))
    print(cf[0],R)
