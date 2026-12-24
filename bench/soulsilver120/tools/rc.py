from rndt import *
R=[]
for st,sd in (("card",1),("card",2),("opt",2),("party",2)):
    a,_,_,_=run(st,(1,4),sd,8,0,"t"); b,_,_,_=run(st,(2,4),sd,8,1,"t")
    A=[a.scr()]
    for i in range(240): a.f(); A.append(a.scr())
    B=[]
    for i in range(480): b.f(); B.append(b.scr())
    A2=[A[0]]+[x for p,x in zip(A,A[1:]) if (x!=p).any()]; 
    dist=[min(int((x!=y).sum()) for y in B[::3]) for x in A2[:12]]
    y=min(B,key=lambda y:int((y!=A[0]).sum()))
    ys,xs=np.nonzero((y!=A[0]).reshape(-1,256)); print(st,sd,"original changes in 4 s:",len(A2)-1,"nearest each",dist,"box",(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else None,flush=True)
    R+=[A[0],y,np.where(y!=A[0],0xffffff,0).astype("u4")]
sheet(R,"o/rc.png",6)
