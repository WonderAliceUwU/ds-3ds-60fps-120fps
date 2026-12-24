# bosses with the codes: do both screens move, steps, same RAM/pictures as the original (x2)? boss state
exec(open("sra/st.py").read()); import numpy as np
CO="<repo>/games/sonicrushadv120/codes.txt"
def go(z,rf,a,c):
    m=SM(z,rf,a,c); q=None; d=[0,0]; P=[]; c0=m.r(0x213d1bc); t=m.t
    for j in range(240):
        m.f("RIGHT" if j%80<50 else "RIGHT+A"); s=m.scr(); P.append(s)
        if q is not None:
            for i in(0,1): d[i]+=bool((s[i]!=q[i]).any())
        q=s
    return m,P,d,(m.r(0x213d1bc)-c0)/(m.t-t)
for z in sys.argv[1:]:
    m,P,d,s=go(z,1,2,None); o=["original x2 %s"%d]
    for a in(0,1,2,4):
        n,R,e,s2=go(z,0,a,CO); o.append("codes x%d %s rate %d %.0f steps/s, equal pictures %d/240"%(a,e,n.now,s2,sum((x==y).all() for x,y in zip(P,R))))
    print(z,"; ".join(o),flush=True)
