# touch route: is the 120 version the original with the touches a frame earlier or later?
from pic import *; from routes import *
F=1/59.8260982880808; base=open(S+"touch.keys").read()
def ks(d):
    f=S+f"touch_{d}.keys"; open(f,"w").write(",".join(f"{float(x.split(':')[0])+d*F/4:.4f}:"+x.split(":",1)[1] for x in base.split(","))); return "@"+f
SECS=5.5
J=[("original",d) for d in(-4,-2,0,2,4)]+[("120",0),("120 x2",0),("120",2)]
with ThreadPoolExecutor(4) as ex: Q=list(ex.map(lambda j:pic(C,ks(j[1]),SECS,j[0]),J))
def seen(o,p,s):
    H={}
    for x in p: H.setdefault(int(x["st"]),set()).add(int(x["h"][s]))
    return sum(not any(int(x["h"][s]) in H.get(int(x["st"])+d,()) for d in(-2,-1,0,1,2,3)) for x in o)
for i,(v,d) in enumerate(J):
    if v=="original": continue
    print(v,"touch shifted",d,"quarters: pictures of each original missing",[(J[k][1],seen(Q[k],Q[i],0),seen(Q[k],Q[i],1)) for k in range(5)])
print("original against shifted original",[(J[k][1],seen(Q[2],Q[k],0)) for k in range(5)],"steps",[int(q["st"][-1]) for q in Q])
