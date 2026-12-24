import sys,random; from wm import *; from tasks import tasks
D=0x20e3800
def go(st,seed,c,T,save=None):
    R=random.Random(seed); m=M(0,4,st,c); hold=0
    while m.t<T:
        if hold<=0: k=R.choice(['A','A','A','B','START','UP','DOWN','LEFT','RIGHT','Y',0,0,'X']); hold=R.randint(8,40); tch=(R.randint(5,250),R.randint(5,185)) if R.random()<.15 else None
        hold-=1; m.f(k,tch) if tch else m.f(k)
    return m
def rate(m,n=120):
    a={x[0]:x for x in tasks(m)}; v=m.r(0x210e1d8); t=m.t; s=m.r(D+0x18); m.f(0,n=n); b=tasks(m); dt=m.t-t
    print('now',m.now,'vblanks/s %.0f'%((m.r(0x210e1d8)-v)/dt),'ticks/s %.1f'%((m.r(D+0x18)-s)/dt),'hz',m.r(D+0x2c),'dt',m.r(D+4),'frameus',m.r(0x21096b4)); print([(hex(x[1])[3:],round((x[4]-a[x[0]][4])/dt)) for x in b if x[0] in a])
m=go('title',5,'new.txt',36); rate(m); m.save(S+'/st/slowA.mln'); im=[m.scr()]
o=M(1,1,'slowA'); rate(o,60); o.f(0,n=60); im.append(o.scr()); sheet(im,S+'/o/slow.png',2)
