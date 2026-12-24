# scroll registers that change in a race route: when, and are they half way
from pic import *; from routes import *
n=sys.argv[1]; p=pic(*R[n],os.environ.get("V","120")); s=p["st"]; real=np.r_[s[1:]!=s[:-1],True]; idx=np.nonzero(real)[0]-1; idx=idx[idx>=0]
from collections import OrderedDict
for e in (0,1):
    for f in ("x","y"):
        for l in range(4):
            v=p["u"][:,e][f][:,l].astype(int); half=whole=0; ex=[]
            for a,b in zip(idx[:-1],idx[1:]):
                if b-a!=2 or v[a]==v[b]: continue
                d=((v[b]-v[a]+256)%512)-256; h=((v[b-1]-v[a]+256)%512)-256
                if abs(2*h-d)<=1: half+=1
                else: whole+=1; ex.append((round(float(p["t"][b]),2),int(v[a]),int(v[b-1]),int(v[b])))
            if half+whole: print("AB"[e],f,l,"half",half,"whole",whole,ex[:40:4])
