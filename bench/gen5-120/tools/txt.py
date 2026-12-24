# letters over time: dark pixels in the text box at each step; original x1, original x4, overworld-only 120, with menus 120
from ab import *
p=S+"/../%s120/%s.mln"%(G,sys.argv[1]); seq=[("A",None,4),(0,None,140),("A",None,4),(0,None,140)]
r=[]
for cd,rf,x in ((None,1,1),(None,1,4),(S+"/%s_old.txt"%G,2,4),(S+"/%s_all.txt"%G,2,4)):
    _,a=run(p,seq,x,cd,rf,0); r.append([int(((z[0][8:26,8:248]&255)<130).sum()) for z in a[rf-1::rf]])
for i in range(0,60,2): print(i,[q[i] for q in r])
print("end",[[k for k in range(1,len(q)) if q[k]!=q[k-1]][-1] for q in r],[sum(a!=b for a,b in zip(q,q[1:])) for q in r])
