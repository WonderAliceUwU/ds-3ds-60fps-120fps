# flips.py STATE SECS KEYS: pictures that change on each screen a second, original at 60 and codes at 120; and lag
from exact import *
st,n,q=sys.argv[1],int(sys.argv[2]),k(sys.argv[3])
for R,A,co in((1,1,None),(2,4,CO)):
    m=M(R,A,state=st,codes=co); m.f(q,n=60); p=m.scr(); c=[0,0]; s=["",""]
    for i in range(n*60*R):
        m.f(q); a=m.scr()
        for j in(0,1): d=(a[j]!=p[j]).any(); c[j]+=d; s[j]+="#" if d else "."
        p=a
    print(st,"R",R,"changed a second top %.0f bottom %.0f"%(c[0]/n,c[1]/n)," ",s[0][:60],s[1][:60])
