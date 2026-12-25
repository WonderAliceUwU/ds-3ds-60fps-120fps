"""phys.py: hero by original step. run(ver,state,script,n): ver 'o','60','120' or a codes path (F from the name); script 'step:KEYS:len' in original steps."""
from lib import *
import sys
H=0x022A4D9C
s32=lambda v:v-(1<<32) if v>>31 else v
R=S+'/repo/games/'
def F_(v): return 1 if v=='o' else 2 if v.replace('ds-60fps','').find('60')>=0 else 4
def path(v): return None if v=='o' else R+'wos/codes.txt' if v=='60' else R+'wos120/codes.txt' if v=='120' else v
def keys(sc,n):
    o=[0]*n
    for p in sc.split():
        a,b,c=p.split(':')
        for i in range(int(a),min(n,int(a)+int(c))): o[i]|=k(b)
    return o
def run(v,st,sc,n,h=H,extra=None,g=None,pre=None,fine=False,x2=4):
    F=F_(v); m=M(0 if F==4 else 1,x2 if F>1 else x2,st,path(v)); K=keys(sc,n); out=[]
    if g is None: g=G_ADDR(m)
    if pre: pre(m,F)
    def smp():
        r=dict(x=s32(m.r(h+0x148)),y=s32(m.r(h+0x14C)),vx=s32(m.r(h+0x18))*F,vy=s32(m.r(h+0x1C))*F,L=m.r(h+0xDC),st=m.r(0x022A6110))
        if extra: r.update(extra(m,F))
        return r
    g0=m.r(g); 
    for i in range(n):
        tgt=g0+(i+1)*F; c=0
        while (m.r(g)-tgt)&0x80000000:
            m.f(K[i]); c+=1
            if fine: out.append(smp())
            if c>40: print('stall',v,i); return out
        if not fine: out.append(smp())
    m.close() if hasattr(m,'close') else None
    return out
def G_ADDR(m):
    p=m.r(0x02145C5C); return p+0x18
