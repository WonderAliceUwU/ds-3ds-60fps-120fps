import sys
A=sys.argv[:]; sys.argv=['x',A[1],A[2],A[3]]
from cmp import *
import collections
# spr.py state script steps: sprites of the half-way picture: outside of what lies between both real ones? drawn with something of neither?
N=int(A[3]); m=M(0,0,A[1],CODES); step=[0]
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): step[0]+=1
exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); F=[]
def dec(o):
    a=o.view('<u2').reshape(256,4); r=[]
    for i,(p,q,s,_) in enumerate(a):
        p,q,s=int(p),int(q),int(s)
        if (p>>8&3)==2: continue
        if 192<=(p&255)<=200 or (q&511) in range(256,320): continue
        x=q&511; x-=512 if x>=256 else 0; y=p&255; y-=256 if y>=192 else 0; r.append((i//128,p&0xff00,q&0xc000,s&0xffff,x,y,i%128))
    return r
for i in range(N*2): 
    k_,t=inp(step[0]); m.f(k_,t); F.append((fld(m,'PHASE'),dec(m.oam.copy()),fld(m,'HZ')))
mv=out=alien=tot=0; ex=[]
for i in range(8,len(F)-1):
    if F[i][0]!=1: continue
    g=[collections.defaultdict(list) for _ in range(2)]
    for j,k_ in((0,i-1),(1,i+1)):
        for s in F[k_][1]: g[j][s[:4]].append(s[4:6])
    for s in F[i][1]:
        tot+=1; a,b=g[0].get(s[:4]),g[1].get(s[:4])
        if not a and not b: alien+=1; ex.append(('alien',i,s)); continue
        if not a or not b: continue
        d=min(max(abs(p[0]+q[0]-2*s[4]),abs(p[1]+q[1]-2*s[5]))/2 for p in set(a) for q in set(b))
        if d>1: out+=1; ex.append(('off %.1f'%d,i,s))
        if not any(p[:2]==s[4:6] for p in a) and not any(p[:2]==s[4:6] for p in b): mv+=1
print(A[1:],'half-way sprites',tot,'at a new place',mv,'off the middle',out,'like neither',alien,ex[:4])
