from ab import *
p=S+"/../%s120/%s.mln"%(G,sys.argv[1])
for h in (1,2,4,8,16,30):
    for nm,cd,rf,x in (("orig",None,1,1),("120 ",S+"/%s_all.txt"%G,2,4),("120code@60",S+"/%s_all.txt"%G,1,2)):
        m,a=run(p,[(0,None,60),("A",None,h),(0,None,90)],x,cd,rf,0); a=a[60*rf:]; q=[int(((z[0][8:26,8:248]&255)<130).sum()) for z in a]; k=[round(i/rf,1) for i in range(1,len(q)) if q[i]!=q[i-1]]
        print("hold",h,nm,len(k),k[:14],k[-1])
