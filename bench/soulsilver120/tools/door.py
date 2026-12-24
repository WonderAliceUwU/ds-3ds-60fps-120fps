"""leaving a building, the map's banner; opening a menu by touch: times in the original, the codes before and now"""
from lk import *
def run(cf,c,st,ks,secs):
    m=M(*cf,st,c); g=keyfn(ks); R=[]
    while m.t<secs: m.f(*g(m.t)); s=m.scr(); R.append((m.t,s,m.now))
    return R
def spans(R):
    lit=lambda s,e:float((s[e]&0xffffff!=0).mean())
    out=[]; prev=None
    for t,s,h in R:
        b=(s[0][4:26,6:130]>>8&255).astype(int); ban=bool((np.abs(b-0xE8)<24).mean()>.35)
        k=("dark" if (s[0]&0xffffff==0).mean()>.98 else "lit")+("+banner" if ban else "")
        if k!=prev: out.append((round(t,2),k)); prev=k
    return out
for name,st,ks,secs in (("leave","boot60","0.2:B:.1 0.6:LEFT:.5 1.3:DOWN:1.6",9),("touch bag","boot60","0.3:30,122:.1",3)):
    for tag,cf,c in (("orig",(1,4),None),("before",(2,4),S+"/old.txt"),("now",(2,4),S+"/c.txt")):
        R=run(cf,c,st,ks,secs); print(name,tag,spans(R)); 
        if name=="touch bag": 
            q=[(round(R[i][0],3)) for i in range(1,len(R)) if (R[i][1][1]!=R[i-1][1][1]).any()][:12]; print("   lower screen changes at",q)
print("buttons of the lower screen in the free overworld")
for ks in ("0.3:B:.1 1:235,110:.12","0.3:B:.1 1:235,20:.12"):
    for tag,cf,c in (("orig",(1,4),None),("now",(2,4),S+"/c.txt")):
        R=run(cf,c,"boot60",ks,3); print(ks[9:],tag,[round(R[i][0],3) for i in range(1,len(R)) if R[i][0]>.9 and (R[i][1][1]!=R[i-1][1][1]).any()][:16]); sheet([R[int(len(R)*f)][1] for f in (.32,.36,.4,.5,.7,.99)],"o/btn_%s.png"%tag,6)
