from ab import *
c=S+"/black_all.txt"; codefile()
for nm,p in (("PC","pct"),("clerk","shopt")):
    for t,cd,rf,x in (("orig x1",None,1,1),("orig x2",None,1,2),("orig x4",None,1,4),("120 x2",c,2,2),("120 x4",c,2,4)):
        for w in (60,61):
            m,a=run(p,[(0,None,w),("A",None,6),(0,None,150)],x,cd,rf,0); a=a[w*rf:]; q=[z[0][152:184,8:236] for z in a]
            print(nm,t,"wait",w,[(i/rf,int((q[i]!=q[i-1]).sum())) for i in range(1,len(q)) if (q[i]!=q[i-1]).any()][:14],flush=True)
