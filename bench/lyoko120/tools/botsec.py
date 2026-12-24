"""botsec.py seed seconds arm9 state : per second, new pictures of the upper screen, steps with a half picture, and the clock's fields"""
from run1 import *
import random
seed,sec,A=map(int,sys.argv[1:4]); s=sys.argv[4]; rnd=random.Random(seed); m=M(2,A,s,C_); m.f(0,None,4); left=0; p=None; ims=[]
G=lambda n:int(m.r(D+4*F.index(n)))
for i in range(sec*60):
    if left==0:
        c_=rnd.random(); left=rnd.choice((4,8,20,40)); t=None; k_=0
        if c_<.55: k_='+'.join(rnd.sample(['UP','UP','LEFT','RIGHT','DOWN','A','B','X','Y'],rnd.choice((1,2))))
        elif c_<.65: t=(rnd.randrange(8,248),rnd.randrange(8,184)); left=4
        elif c_<.70: k_='START'; left=4
    left-=1
    if i%60==0: nw=0;hf=0;go=0;pk=0;us=0
    for _ in range(2):
        m.f(k_,t); a=m.scr(); nw+=p is not None and (a[0]!=p[0]).any(); p=a; hf+=G('HALF')!=0; go+=G('GO')!=0; pk=max(pk,G('PEAK')); us+=G('USEDOK')!=0
    if i%60==59: ims.append(a); print(i//60,'new',int(nw),'half',hf,'go',go,'peak',pk,'usedok',us,'begin',G('BEGIN'),'scene',hex(m.r(0x020FF554)),'curn',hex(G('CURN')))
sheet(ims,'o/botsec.png',8)
