# overworld + menus folders, without battles: title, main menu, and a wild battle against the original
from ab import *
import ab
f=S+"/%s_nob.txt"%G; open(f,"w").write(open(R+f"{G}120/codes.txt").read()+open(R+f"{G}120menus/codes.txt").read())
m,b=run("title120",[(0,None,100)],4,f,2,20); q=[z[1].tobytes() for z in b[-100:]]; print(G,"title changes",sum(x!=y for x,y in zip(q,q[1:])),"/ 99")
d=sys.argv[1]; seq=[(d,None,60),(0,None,900),(0,(128,80),6),(0,None,60),(0,(60,40),6),(0,None,500)]
_,a=run("prebat",seq,4,None,1,0); m,b=run("prebat",seq,4,f,2,0)
for s in(0,1): print(G,"battle screen",s,"changes",sum((x[s]!=y[s]).any() for x,y in zip(a,a[1:])),"->",sum((x[s]!=y[s]).any() for x,y in zip(b,b[1:])),"turns",m.r(0x023CE018),"A",m.r(0x023CE014))
sheet([a[-1],b[-1],a[1000],b[2000]],"see_%s.png"%G,4)
