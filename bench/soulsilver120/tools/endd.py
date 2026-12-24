from rndt import *
R=[]
for st,sd in (("card",1),("card",2),("gear",1),("opt",2),("party",2),("boot60",2)):
    a,na,pa,_=run(st,(1,4),sd,8,0,"t"); b,nb,pb,_=run(st,(2,4),sd,8,1,"t"); print(st,[hex(x) for x in pa[:4]])
    A=[]
    for i in range(90): a.f(); A.append(a.scr())
    best=(1<<30,)
    for i in range(180):
        b.f(); s=b.scr()
        for q in A[::3]:
            d=int((q!=s).sum())
            if d<best[0]: best=(d,q,s)
    print(st,sd,"nearest over 1.5 s",best[0]); R+=[best[1],best[2],np.where(best[1]!=best[2],0xffffff,0).astype("u4")]
sheet(R,"o/end.png",9)
