"""rnd.py state seed n : random keys and touches, with savestates in between; steps, 120 Hz, stuck"""
from lib import *
import sys,random
st,sd,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); R=random.Random(sd); m=M(0,4,st,C_); m.f(0,None,8); K=['A','B','X','Y','LEFT','RIGHT','UP','DOWN','L','R','START']
hz=collections.Counter(); g0=m.r(S_); stuck=mx=0; last=g0; q=0;t=None; mode=collections.Counter(); chg=0; pm=None; back=[]
for i in range(n):
    if i%6==0:
        q=k(R.choice(K)) if R.random()<.7 else 0; t=(R.randrange(20,240),R.randrange(20,180)) if R.random()<.35 else None
    if i%600==599:
        m.save('/tmp/none' if 0 else S+f'/o/r{sd}.mln'); m.load(S+f'/o/r{sd}.mln')
    t1=m.t+1/59.8261
    while m.t<t1-1e-4: m.f(q,t); hz[m.now]+=1
    g=m.r(S_); stuck=0 if g!=last else stuck+1; mx=max(mx,stuck); last=g; lim=m.r(0x02134C74)&255; mode[lim]+=1; chg+=(pm is not None and pm!=lim); pm=lim
print(st,sd,'pictures at 60/120 Hz',hz[1],hz[2],'steps',last-g0,'limiter',dict(mode),'changes play/menu',chg,'longest wait (1/60 s)',mx,'halves',m.r(0x023D4C20)); m.shot(f'o/rnd_{st}_{sd}.png')
