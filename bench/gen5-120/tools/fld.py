from ab import *
import collections
allc=codefile(); o=S+"/%s_old.txt"%G
open(o,"w").write(open(R+f"{G}120/codes.txt").read()+open(R+f"{G}120battle/codes.txt").read())
for st in sys.argv[2:]:
    x=int(sys.argv[1]); q=[("DOWN",None,60),("LEFT",None,60),("UP",None,60),("RIGHT",None,60)]
    p=S+"/../%s120/%s.mln"%(G,st); r={}
    for nm,c in (("old",o),("new",allc)):
        m,b=run(p,q,x,c,2,10); r[nm]=[z[0].tobytes() for z in b]; r[nm+"l"]=[z[1].tobytes() for z in b]; r[nm+"r"]=bytes(m.ram[:0x3C0000])
    ch=lambda k:sum(a!=b for a,b in zip(r[k],r[k][1:]))
    so=set(r["old"])
    print(st,"x",x,"upper changes",ch("old"),ch("new"),"same pictures",sum(a==b for a,b in zip(r["old"],r["new"])),"/",len(r["old"]),"present",sum(a in so for a in r["new"]),"lower",ch("oldl"),ch("newl"),flush=True)
