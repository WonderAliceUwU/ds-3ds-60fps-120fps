import sys,re; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
from collections import Counter
def sites():
    R=[]
    for l in open("out/sb/arm9.txt"):
        q=l.rstrip().split("\t")
        if len(q)>2: R.append((q[0].strip().rstrip(":"),q[2],q[3].split("@")[0].strip() if len(q)>3 else ""))
    S={}
    for i,(a,op,arg) in enumerate(R):
        k=re.match(r"(\w+), (\[\w+(?:, #\d+)?\])$",arg) if op.startswith("ldr") else None
        if not k or "sp" in k[2]: continue
        for j in range(i+1,min(i+8,len(R))):
            x=re.match(rf"(\w+), {k[1]}, #(\d+)$",R[j][2]) if re.match("(sub|add)",R[j][1]) else None
            if x:
                if int(x[2])>64: break
                for l in range(j+1,min(j+5,len(R))):
                    if R[l][1].startswith("str") and R[l][2]==f"{x[1]}, {k[2]}": S[int(R[j][0],16)]=(R[j][1],x[2],k[2]); break
                break
            if R[j][2].startswith(k[1]+",") and not R[j][1].startswith(("cmp","str","tst")): break
    return S
if __name__=="__main__":
    S=sites(); S={a:v for a,v in S.items() if a<0x20c8000 and not 0x20b6000<=a<0x20ba000}; print("sites",len(S))
    for st in sys.argv[2:]:
        R=[]
        for new in (0,1):
            mm=load(st,new); c=Counter(); wm.exec_on(*S); cb=CALLBACK(lambda pc,r: c.__setitem__((pc,r[4]),c[(pc,r[4])]+1)); L.wm_cb(C.cast(cb,C.c_void_p))
            for key in ("RIGHT","LEFT+B",0,"A","Y"): mm.f(key,n=24*mm.fr)
            wm.hooks_off(); wm.events(); R.append(c)
        P=[Counter(),Counter()]
        for i in (0,1):
            for (pc,_),n in R[i].items(): P[i][pc]+=n
        for pc in sorted(P[1]):
            o,n=P[0][pc],P[1][pc]
            if n>=20 and n>1.8*max(o,1): print("SITE",hex(pc),*S[pc],st,o,n,flush=True)
