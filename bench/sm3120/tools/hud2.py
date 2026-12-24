"""hud2.py state script n: in play, per hardware sprite place: how often each on-screen sprite's (x,y) and tile changes at 120"""
from lib import *
import sys
st,sc,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); m=M(0,4,st,C_); m.f(0,None,8); P=None; T=collections.defaultdict(list); c=0; g3=[]
for i,(q,t) in enumerate(seq(sc,n)):
    t1=m.t+1/59.82610
    while m.t<t1-1e-4:
        m.f(q,t); c+=1; o=m.oam.view('<u2').reshape(2,128,4).copy()
        if P is not None and m.r(0x02134C74)&255:
            for e in(0,1):
                for a in range(128):
                    x,y=P[e,a],o[e,a]
                    if (x[0]&0x300)==0x200 or (y[0]&0x300)==0x200: continue
                    if (x[:3]!=y[:3]).any(): T[(e,int(y[2]&1023),int(y[1]>>14),int(y[0]>>14))].append((c,int(y[1]&511)-int(x[1]&511),int(y[0]&255)-int(x[0]&255),int(y[2])-int(x[2])))
        P=o
print(st,'sprites on',[(e,int((((P[e,:,0]&0x300)!=0x200)).sum())) for e in(0,1)])
for k_,v in sorted(T.items(),key=lambda x:-len(x[1]))[:14]: print('  ',k_,len(v),collections.Counter(b[0]-a[0] for a,b in zip(v,v[1:])).most_common(4),v[:4])
