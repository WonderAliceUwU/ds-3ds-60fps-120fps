from tour import *
c=codefile(); v1=S+"/%s_v1.txt"%G; old=S+"/%s_old.txt"%G
for n in ("bag","pre"):
    st,seq=SC[n]; r={k:run(st,seq,x,cd,1,0)[1] for k,x,cd in (("orig",4,None),("overworld+battle",4,old),("v1",4,v1),("now",4,c))}
    for k in ("overworld+battle","v1","now"):
        d=[int((x!=y).sum()) for x,y in zip(r["orig"],r[k])]; ii=[i for i,v in enumerate(d) if v]
        so=[z.tobytes() for z in r["orig"]]; near=sum(r[k][i].tobytes() in so[max(0,i-2):i+3] for i in ii)
        print(G,"60 Hz",n,k,"unequal",len(ii),"of which the same picture a step or two away",near,"others' worst",max([d[i] for i in ii if r[k][i].tobytes() not in so[max(0,i-2):i+3]],default=0),flush=True)
if G=="black":
    for st in("surf","route1"):
        p=S+"/../black120/%s.mln"%st; q=[("DOWN",None,60),("LEFT",None,60),("UP",None,60),("RIGHT",None,60)]
        a=run(p,q,4,old,2,10)[1]; b=run(p,q,4,c,2,10)[1]; box=[]
        for x,y in zip(a,b):
            ys,xs=np.nonzero(x[0]!=y[0]); 
            if len(ys): box.append((ys.min(),ys.max()))
        print(st,"unequal",len(box),"rows",min(z[0] for z in box),max(z[1] for z in box))
