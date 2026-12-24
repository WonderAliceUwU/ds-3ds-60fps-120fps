from ab import *
import collections
p=S+"/../%s120/%s.mln"%(G,sys.argv[1]); seq=[(0,None,60)]+[("A",None,4),(0,None,170)]*3
six=R+f"{G}/codes.txt"
for nm,cd,rf,x in (("orig x1",None,1,1),("orig x4",None,1,4),("60 code",six,1,2),("120",S+"/%s_all.txt"%G,2,4)):
    m,a=run(p,seq,x,cd,rf,0); q=[int(((z[0][8:26,8:248]&255)<130).sum()) for z in a]; k=[round(i/rf,1) for i in range(1,len(q)) if q[i]!=q[i-1]]
    b=[round(z,1) for z in k]; g=[[z-60-174*j for z in b if 60+174*j<z<=60+174*(j+1)] for j in range(3)]; print(nm,[(len(u),round(u[0],1),round(u[-1],1),round(u[-1]-u[0],1)) for u in g if u])
