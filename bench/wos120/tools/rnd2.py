"""rnd2.py state seed n [refresh arm9 old] : random keys and touches with save states in between: steps, 120 Hz, frozen pictures, aborts"""
from lib import *
import sys,random
st,sd,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); rf=int(sys.argv[4]) if len(sys.argv)>4 else 0; a9=int(sys.argv[5]) if len(sys.argv)>5 else 4
R=random.Random(sd); m=M(rf,a9,None if st=='-' else st,S+'/old120.txt' if len(sys.argv)>6 else C_)
if len(sys.argv)>6:
    m.f(0,None,120); m.save(f'o/old{sd}.mln'); m=M(rf,a9,None,C_); m.load(S+f'/o/old{sd}.mln')
K=['A','B','X','Y','LEFT','RIGHT','UP','DOWN','L','R','START','START']; hz=collections.Counter(); D=0x02113800; q=0;t=None; P=None; still=mx=0; st0=m.r(D+12); menu=0; new=[0,0]
for i in range(n):
    if i%6==0: q=k(R.choice(K)) if R.random()<.7 else 0; t=(R.randrange(10,246),R.randrange(10,186)) if R.random()<.35 else None
    if i%600==599: m.save(S+f'/o/r{st}{sd}.mln'); m.load(S+f'/o/r{st}{sd}.mln')
    t1=m.t+1/59.8261
    while m.t<t1-1e-4:
        m.f(q,t); hz[m.now]+=1; a=m.scr(); d=[bool((a[e]!=P[e]).any()) if P is not None else False for e in(0,1)]; new=[new[e]+d[e] for e in(0,1)]; still=0 if any(d) else still+1; mx=max(mx,still); P=a
    menu+=m.r(D+8)==1
print(st,sd,'refresh',rf,'x',a9,'pictures 60/120',hz[1],hz[2],'steps on the way',m.r(D+12)-st0,'expected',n//2,'menu share %d%%'%(100*menu//n),'new up/low',new,'longest still',mx,'held',m.r(D+44)); m.shot(f'o/rnd_{st}_{sd}_{a9}{rf}.png')
