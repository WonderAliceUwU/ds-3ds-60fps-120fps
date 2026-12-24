"""fl.py state keys secs: pictures unlike both neighbours while those are alike (something shown for one refresh)"""
from lk import *
st,ks,secs=sys.argv[1],sys.argv[2],float(sys.argv[3]); g=keyfn(ks); sm=lambda a:np.stack([(a>>s&255).reshape(-1,48,4,64,4).mean((2,4)) for s in(16,8,0)],-1)
for cf in ((1,4),(2,4)):
    m=M(*cf,st,S+"/c.txt" if cf[0]==2 else None); Q=[]; bad=[]; ims=[]
    while m.t<secs:
        m.f(*g(m.t)); a=m.scr(); Q.append((a,sm(a&0xF8F8F8),m.t)); Q=Q[-3:]
        if len(Q)==3:
            x,y,z=[q[1] for q in Q]
            for s in (0,1):
                xz=np.abs(x[s]-z[s]).mean(); e=min(np.abs(y[s]-x[s]).mean(),np.abs(y[s]-z[s]).mean())
                if e>.5 and e>1.6*xz: bad.append((round(Q[1][2],2),s,round(float(e),1),round(float(xz),1))); ims+=[q[0] for q in Q] if len(ims)<24 else []
    print(st,cf,"flashes",len(bad),bad[:8])
    if cf[0]==2 and ims: sheet(ims,"o/fl_%s.png"%st,9)
