from ab import *
g=sys.argv[1]; p=S+"/../%s120/%s.mln"%(G,g)
for h in (3,4,6,8):
    for nm,cd,rf,x in (("orig",None,1,1),("120 ",S+"/%s_all.txt"%G,2,4)):
        r=[]
        for w in range(60,64):
            m,a=run(p,[(0,None,w),("A",None,h),(0,None,75)],x,cd,rf,0); a=a[w*rf:]; q=[int(((z[0][8:26,8:248]&255)<130).sum()) for z in a]; r.append([i/rf for i in range(1,len(q)) if q[i]!=q[i-1]][-1])
        print("hold",h,nm,r,np.mean(r),flush=True)
