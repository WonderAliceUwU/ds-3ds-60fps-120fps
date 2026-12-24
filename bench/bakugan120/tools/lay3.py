from wm import *
import sys,collections
# lay.py state: moving scroll registers per picture at 120
st=sys.argv[1]; n=int(sys.argv[2]); a,b=int(sys.argv[3]),int(sys.argv[4]); m=M(2,4,st,CODES)
for x in(0x04001010,0x04001014,0x04001018,0x04001038): mem_on(x,x+4)
cur={}; T=collections.defaultdict(list)
for i in range(n):
    s=i//2; q=(s//60)%6; f=s%60; k_=0;t=None
    if st=='h_city': t=(60,60) if s<100 else (200,150)
    else: k_=1 if q in(0,3,4) and f<10 else 0; t=(238,48) if q==1 and f<10 else None
    m.f(k_,t)
    for x in m.events(): cur[int(x['addr'])]=int(x['val'])
    ic=[tuple(int(z) for z in(o[1]&511,o[0]&255)) for o in m.oam[0x400:0x800].view('<u2').reshape(-1,4) if (int(o[0])>>8&3)!=2 and int(o[0])&255!=192][:0]
    for k in cur: T[k].append(cur[k])

for k,v in T.items():
    ch=[i for i in range(1,len(v)) if v[i]!=v[i-1]]
    if ch: print(st,hex(k),'changes',len(ch),[hex(x) for x in v[max(ch[0]-2,0):ch[0]+44]])
