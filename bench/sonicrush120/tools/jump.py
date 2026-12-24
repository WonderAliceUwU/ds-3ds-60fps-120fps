# sprites whose half-way place is outside of what lies between both real ones
from exact import *
z=sys.argv[1]; Q=play(z,int(sys.argv[2]),int(sys.argv[3]),4,"repo/games/sonicrush120/codes.txt"); n=0; c=collections.Counter(); R=[]
for j in range(3,len(Q)-1):
    a,h,b=Q[j-1],Q[j],Q[j+1]
    if h["vb"]!=h["sv"]-1 or h["now"]!=2 or not h["mix"]: continue
    for e in(0,1):
        d=h["d"][2*e:2*e+2]
        # every sprite of the half must be the real one moved back: same index in OAM
        for i,(p,q) in enumerate(zip(h["sp"][e],b["sp"][e])):
            if p[2:]!=q[2:]: c["order"]+=1; continue
            bk=(p[0]-q[0],p[1]-q[1])     # moved back by
            pr=[s for s in a["sp"][e] if s[3:]==q[3:] and abs(s[0]-(q[0]+2*bk[0]))<=1 and abs(s[1]-(q[1]+2*bk[1]))<=1]
            lv=bk==(half(d[0]),half(d[1]))
            c["ok" if pr else "new, as the level" if lv else "new, still" if bk==(0,0) else "NO SOURCE"]+=1
            if not pr and not lv and bk!=(0,0): R.append((j,e,q,bk,tuple(d)))
print(z,dict(c)); 
import pickle
t=collections.Counter((r[2][2],r[2][3:]) for r in R)
for k_,n in t.most_common(9): print("  ",k_,n,[(r[0],r[2][:2],r[3],r[4]) for r in R if (r[2][2],r[2][3:])==k_][:4])
