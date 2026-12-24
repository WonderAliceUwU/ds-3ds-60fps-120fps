"""pair.py state keys t0 t1 : original pictures and the nearest of the codes, difference"""
from lk import *
st,ks,t0,t1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]); g=keyfn(ks); O=[];P=[]
o=M(1,4,st)
while o.t<t1: o.f(*g(o.t)); O.append((o.t,o.scr()))
p=M(2,4,st,S+"/c.txt")
while p.t<t1+.1: p.f(*g(p.t)); P.append((p.t,p.scr()))
ims=[]
for i,(t,a) in enumerate(O):
    if t<t0 or not (a!=O[i-1][1]).any(): continue
    d,j=min((int((b!=a).sum()),j) for j,(u,b) in enumerate(P) if abs(u-t)<.06); print("%.3f"%t,d,"%.3f"%P[j][0],end=" | ")
    x=np.where(P[j][1]!=a,0xffffff,(a>>2)&0x3f3f3f); ims+=[a,P[j][1],x]
sheet(ims[:27],"o/pair.png",9)
