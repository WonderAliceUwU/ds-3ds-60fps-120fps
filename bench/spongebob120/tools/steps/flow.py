import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from us import *
for new in (0,1):
    mm=loadu("un1" if SIX else "ub1",new); P=[]
    for i in range(24): mm.f(0,n=2*mm.fr if not new else FR-1 or 1); P.append((mm.screens()[0]>>8&255).astype("f4")[125:190,85:150].copy())
    r=[]
    for a,b in zip(P,P[1:]):
        best=min(((np.abs(a[8:-24,4:-4]-b[8+dy:41+dy,4+dx:61+dx]).mean(),dy,dx) for dy in range(-8,25) for dx in (-2,-1,0,1,2)))
        r.append((best[1],best[2]))
    print(("per 1/60" if SIX else "per 1/120") if new else "per 1/30",r)
# words of RAM that change in every step at the same pace per step, of any shape: halfwords too
def ser(new,n):
    mm=loadu("un1" if SIX else "ub1",new); S=[]
    for i in range(n): mm.f(0,n=1 if new else 2); S.append(mm.ram[:0x3C0000].view("<i2").copy())
    return np.stack(S).astype("i4")
a,b=ser(0,16),ser(1,16)
def m(S): d=(np.diff(S,axis=0)+32768)%65536-32768; q=np.sort(d,axis=0)[len(d)//2]; return q,(d==q).sum(0),(d!=0).sum(0)
qa,na,ca=m(a); qb,nb,cb=m(b)
ok=(qa!=0)&(qa==qb)&(na>=10)&(nb>=10)&(np.abs(qa)!=1)&(qa!=256)
for i in np.nonzero(ok)[0][:40]: print(hex(0x2000000+2*int(i)),int(qa[i]),a[:4,i].tolist(),b[:4,i].tolist())
