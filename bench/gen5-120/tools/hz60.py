# at 60 Hz with no register: original against the three folders
from tour import *
class M0(M): pass
c=codefile()
for n in sys.argv[1:]:
    st,seq=SC[n]; _,a=run(st,seq,4,None,1,0); _,b=run(st,seq,4,c,1,0)
    d=[int((x!=y).sum()) for x,y in zip(a,b)]; print(G,"60 Hz",n,"equal",sum(v==0 for v in d),"/",len(d),"worst",max(d),flush=True)
