# eq.py [routes]: are the original's pictures there, on both screens, and how many new ones a step
from pic import *; from routes import *
from collections import defaultdict
V=os.environ.get("V","120")
def eq(n):
    st,k,secs=R[n]; o=pic(st,k,secs); p=pic(st,k,secs,V); r=[f"{n}: {len(o)} / {len(p)} pictures, at 120: {(p['now']==2).mean():.0%}"]
    H=defaultdict(set)
    for s in (0,1):
        H.clear()
        for x in p: H[int(x["st"])].add(int(x["h"][s]))
        bad=[i for i,x in enumerate(o) if not any(int(x["h"][s]) in H.get(int(x["st"])+d,()) for d in (-2,-1,0,1,2,3))]
        ch=(o["h"][1:,s]!=o["h"][:-1,s]).sum(); cp=(p["h"][1:,s]!=p["h"][:-1,s]).sum()
        r.append(f"   screen {s}: original pictures missing {len(bad)} {[(round(float(o['t'][i]),2),int(o['st'][i])) for i in bad[:6]]}; changes {ch} -> {cp}")
    r.append(f"   last step {o['st'][-1]} / {p['st'][-1]}")
    return "\n".join(r)
if __name__=="__main__":
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(eq,sys.argv[1:] or R): print(x,flush=True)
