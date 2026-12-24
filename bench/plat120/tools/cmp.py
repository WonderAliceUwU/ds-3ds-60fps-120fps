"""cmp.py state keys secs [sheet]: original at 60 Hz against the codes at 120, step by step in time. Real pictures equal? pictures per second."""
from lk import *
st,keys,secs=sys.argv[1:4]; secs=float(secs); g=keyfn(keys); st=None if st=="-" else st
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}; Dt=lab["D"]
o=M(1,4,st)
O=[];P=[]
while o.t<secs: o.f(*g(o.t)); O.append((o.t,o.scr()))
p=M(2,4,st,S+"/c.txt")
while p.t<secs:
    p.f(*g(p.t)); P.append((p.t,p.scr(),p.now,p.r(Dt),p.r(Dt+4),p.r(Dt+16),p.r(Dt+44),p.r(Dt+48)))
if __name__=="__main__":
    to=np.array([x[0] for x in O]); new=sum((P[i][1]!=P[i-1][1]).any() for i in range(1,len(P))); od=[(t,a) for i,(t,a) in enumerate(O) if i and (a!=O[i-1][1]).any() and t>.4 and t<secs-.2]
    # each picture of the original: where is it in the codes' run?
    miss=[]; lag=[]; pt=np.array([x[0] for x in P])
    for t,a in od:
        c=[i for i in range(len(P)) if -.12<pt[i]-t<.2]; d=[(int((P[i][1]!=a).sum()),abs(pt[i]-t),i) for i in c]; b=min(d); lag.append(pt[b[2]]-t)
        if b[0]: miss.append((round(t,2),b[0],int((P[b[2]][1][0]!=a[0]).sum()),b[2],P[b[2]][4]-P[b[2]][5]))
    print("codes: pictures",len(P),"different",new,"| original: different",len(od),"not found in the codes' run",len(miss),"lag ms %.0f..%.0f"%(1000*min(lag or [0]),1000*max(lag or [0])),"| hz",sorted(set(x[2] for x in P)),"shown",P[-1][6],"late",P[-1][7],"mode",P[-1][3])
    print("  (t, pixels, of them above, i, phase)",miss[:int(os.environ.get("N","14"))])
    if len(sys.argv)>4:
        i0=int(sys.argv[4]); sheet([P[i][1] for i in range(i0,i0+24)],"o/cmp.png",8)
