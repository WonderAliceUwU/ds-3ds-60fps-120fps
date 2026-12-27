# pictures where the whole view moves and comes back at once: A, B, D with A = D and B apart. Per 1/120 step here, per 1/30 in the original
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
def shift(a,b):
    a=a.astype("f4");b=b.astype("f4"); best=None
    for dy in range(-2,3):
        for dx in range(-2,3):
            e=np.abs(a[20:172,10:246]-b[20+dy:172+dy,10+dx:246+dx]).mean()
            if best is None or e<best[0]: best=(e,dx,dy)
    return best[1:]
st=sys.argv[1]; seed=int(sys.argv[2]); fixed=sys.argv[3] if len(sys.argv)>3 else None
for new in (0,1):
    mm=load(st,new); R=random.Random(seed); P=[]; out=[]; k=0
    for i in range(12*60):
        if i%20==0: k=fixed or R.choice(["RIGHT","LEFT","RIGHT+B","LEFT+B","_","UP","DOWN","B"]); 
        for _ in range(mm.fr):
            mm.f(k,n=1); p=(mm.screens()[0]>>8&255).astype("i2").copy()
            if P and (P[-1]==p).all(): continue
            P.append(p); P=P[-3:]
            if len(P)==3:
                a,b,d=P; ab=int((abs(a-b)>24).sum()); ad=int((abs(a-d)>24).sum()); bd=int((abs(b-d)>24).sum())
                if min(ab,bd)>800 and ad<.25*min(ab,bd): out.append((round(i/60,2),k,ab,ad,shift(a,b)))
    print(st,seed,"120" if new else "30 ",len(out),out[:7])
