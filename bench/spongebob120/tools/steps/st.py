# st.py what state...: original against the steps codes, from the same state
# SB60=1 in the environment, here and in the tools that import this: the 60 fps codes, with the states n6X and o6X of mk60st.py
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); import who, time, resource, os; from who import *
sg=lambda v:int(v)-(1<<32) if int(v)>>31 else int(v)
SIX=bool(os.environ.get("SB60")); FR=1 if SIX else 2; LAB="60 " if SIX else "120"
CODES=f"games/spongebob{'60' if SIX else '120'}/codes.txt"
def load(st,new,arm9=4):
    mm=M("spongebob120",refresh=FR if new else 1,arm9=arm9,sav="",state=("n6" if new else "o6")+st if SIX else st,codes=CODES if new else None if SIX else "bench/spongebob120/tools/heap.txt"); who.m=mm; mm.fr=FR if new else 1; mm.f(0,n=8*mm.fr); return mm
def body(mm):
    s=set(); cb=CALLBACK(lambda pc,r: s.add(r[0])); wm.exec_on(0x2085588); L.wm_cb(C.cast(cb,C.c_void_p)); mm.f("RIGHT",n=20); mm.f("LEFT+B",n=20); wm.hooks_off(); wm.events(); return sorted(s)[0]
def move(st):
    mm=load(st,0); b=body(mm); print(st)
    for new in (0,1):
        for keys in ("RIGHT*30 0*14","0*4 B*30 0*40","0*4 B*4 0*40","LEFT*24 LEFT+B*20 LEFT*30"):
            mm=load(st,new); mm.f(0,n=16*mm.fr); q=mm.r(b+16); g=lambda:(sg(mm.r(q))/65536,sg(mm.r(q+4))/65536); a=g(); X=[]; pk=0; i=0
            for k in keys.split():
                key,n=k.split("*"); key=0 if key=="0" else key
                for _ in range(int(n)):
                    mm.f(key,n=mm.fr); i+=1; z=g(); pk=max(pk,z[1]-a[1])
                    if i%6==0: X.append((round(z[0]-a[0],2),round(z[1]-a[1],2)))
            print("  ",("30 ",LAB)[new],keys.ljust(26),"top",round(pk,2),"x",*[x[0] for x in X],"" if "B" not in keys else "| y",*([x[1] for x in X] if "B" in keys else []))
def cost(st):
    ks=["RIGHT","RIGHT+B","UP","LEFT","LEFT+B","DOWN"]; r=[]
    for a9 in (4,2,1):
        mm=load(st,1,a9); s=0; last=mm.r(0x217116C); seen=set(); n=300
        for i in range(n*FR):
            mm.f(ks[(i//60)%6]); c=mm.r(0x217116C); s+=c!=last; last=c; seen.add(hash(mm.screens().tobytes()))
        r.append(f"x{a9} steps/s {s/5:.0f} pics/s {len(seen)/5:.0f}")
    print(st," | ".join(r),flush=True)
if __name__=="__main__":
    for s in sys.argv[2:]: globals()[sys.argv[1]](s)
