# codes on with no 120 Hz: same pictures as the overworld codes alone
from tour import *
c=S+"/%s_all.txt"%G; o=S+"/%s_old.txt"%G
for n in ("bag","main"):
    st,seq=SC[n]; _,a=run(st,seq,2,o,1,0); m,b=run(st,seq,2,c,1,0)
    print(G,n,"at 60: same pictures",sum((x[0]==y[0]).all() and (x[1]==y[1]).all() for x,y in zip(a,b)),"/",len(a),"A",m.r(0x023CE014),"refresh",m.now)
