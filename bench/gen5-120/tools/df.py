from ab import *
allc=S+"/%s_all.txt"%G; o=S+"/%s_old.txt"%G; st=sys.argv[1]; p=S+"/../%s120/%s.mln"%(G,st); q=[("DOWN",None,60),("LEFT",None,60)]
_,a=run(p,q,4,o,2,10); mm,b=run(p,q,4,allc,2,10); n=0; ims=[]
for i,(x,y) in enumerate(zip(a,b)):
    d=x[0]!=y[0]
    if d.any():
        ys,xs=np.nonzero(d); n+=1
        if n<12: print(i,int(d.sum()),(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())))
        if n in(5,6,7,8): ims+=[x,y]
sheet(ims,"see.png",8)
