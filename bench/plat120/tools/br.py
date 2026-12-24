from lk import *
st,ks,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]); g=keyfn(ks)
for cf in ((1,4),(2,4)):
    m=M(*cf,st,S+"/c.txt" if cf[0]==2 else None); R=[]
    while m.t<secs:
        m.f(*g(m.t)); v=(hex(m.rh(0x0400006C)),hex(m.rh(0x0400106C)))
        if not R or R[-1][1]!=v: R.append((round(m.t,3),v))
    print(cf,len(R)); print(R[:44])
