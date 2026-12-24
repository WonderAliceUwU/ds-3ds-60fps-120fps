from lk import *
lab={l.split()[1]:int(l.split()[0],16) for l in open("labels")}
ks="0.3:RIGHT:.1 0.8:RIGHT:.1 1.3:RIGHT:.1 1.8:RIGHT:.1 3.2:DOWN:.1 4.4:RIGHT:.1"; g=keyfn(ks); R=[];O=[]
m=M(1,4,"summ")
while m.t<6: m.f(*g(m.t)); O.append((m.t,m.scr()))
p=M(2,4,"summ",S+"/c.txt"); P=[]
while p.t<6: p.f(*g(p.t)); P.append((p.t,p.scr()))
def at(L,t): return min(L,key=lambda x:abs(x[0]-t))[1]
for a,b in ((1.8,3.2),(3.2,4.4),(4.4,6)):
    o=[x for t,x in O if a<=t<b]; q=[x for t,x in P if a<=t<b]; op=[x for t,x in O if a-.15<=t<b+.1]
    n=lambda L:sum((x!=y).any() for x,y in zip(L,L[1:])); u=[x for i,x in enumerate(o) if i and (x!=o[i-1]).any()]
    dis=[min(int((x!=y).sum()) for y in q) for x in u]
    print(a,b,"different: original",n(o),"codes",n(q),"| original's pictures not found",sum(d>0 for d in dis),"of",len(dis),"worst",max(dis or [0]))
R=[at(O,t) for t in (2.2,2.6,3,3.36,3.5,3.8,4.2,5)]+[at(P,t) for t in (2.2,2.6,3,3.36,3.5,3.8,4.2,5)]
i=min(range(len(P)),key=lambda i:abs(P[i][0]-3.4)); R+=[x for t,x in P[i:i+8]]
sheet(R,"o/pg.png",8)
