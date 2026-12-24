# HUD and menu sprites against the 3D: in one tick, every layer must take equal steps and end together. OAM steps per pass, all scenes
import sys; from wm import *
D=0x20e3800; O=D+0x680
def go(st,ks,secs):
    m=M(0,4,st,'new.txt'); mv={}; ex=[]; bad=0; n=0; prev=None; jumps=0
    while m.t<secs:
        k=0
        for t,(key,d) in ks.items():
            if t<=m.t<t+d: k=key
        m.f(k); acc=m.r(D+0x1c)
        for g in (0,1):
            b=O+g*0xa00; c=min(m.r(b),32); L=[]
            for i in range(c):
                w,s,tk=[m.r(b+0x10+12*i+4*j) for j in range(3)]; f=lambda v:((v&0xffff)-((v&0x8000)<<1),(v>>16)-((v>>16&0x8000)<<1))
                L.append((f(s),f(tk))); key=f(s); mv[key]=mv.get(key,0)+1; jumps=max(jumps,*map(abs,key))
            n+=c
            if c and not any(all((s[0]*(6-a)//6,s[1]*(6-a)//6)==t or t==(0,0)==((0,0) if a==6 else 1) for s,t in L) for a in range(7)): bad+=1; ex.append((round(m.t,3),L[:4]))
    print(st,'moving sprites seen',n,'not where the 3D clock says',bad,'biggest step',jumps,ex[:2],'steps',sorted(mv,key=mv.get)[::-1][:8])
for a in (('main',{.3:('A',.1)},5),('extras',{.3:('RIGHT',.1)},2),('mini',{.3:('A',.1)},4),('street',{.3:('RIGHT',2)},4),('park',{.3:('RIGHT',2)},4),('mg3',{.3:('A',.1)},4),('mg1',{.3:('A',.1)},4),('win',{1:('A',.1)},5),('pick',{.1:('A',.1)},5)): go(*a)
