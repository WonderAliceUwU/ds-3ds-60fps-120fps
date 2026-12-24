"""post.py state A|o kind code arg secs"""
from cmpa import *
import msg,wm
st,A,k,c,a,secs=sys.argv[1],sys.argv[2]=='A',int(sys.argv[3]),int(sys.argv[4],16),int(sys.argv[5],16),float(sys.argv[6])
n=2 if A else 1; m=M('bfny120',n,4,st,msg.codes('games/bfny120/codes.txt' if A else None)); P=[]
print('%08X'%m.r(0x02028E44))
for i in range(int(secs*60)):
    if i==60: msg.post(m,k,c,a)
    m.f(KEY['A'] if i>200 and i//12%10==0 else 0,None,n=n)
    if i%max(1,int(secs*60/24))==0: P.append(m.screens())
print('mission',m.r(0x021614F4),m.r(0x021614F8),'flag',m.r(msg.FLAG)); wm.sheet(P,'out/bfny120/post.png',8,1)
