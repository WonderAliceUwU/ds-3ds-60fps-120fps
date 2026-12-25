"""modes.py codes [test...]: changes of mode in one mission. Steps a second and mode after each; the original's 60 is 60.
late: codes turned on in mid play · hz60: the display does not do 120 · x1, x2 · pause: open and close fast · fade: pause pressed during a fade"""
from cmpa import *
import msg
F=sys.argv[1]; T=sys.argv[2:] or 'late hz60 back pause boot'.split(); S=0x02172A98; st='p2_0'
def say(n,m,a,secs,p=None): print(f'{n}: steps a second {(m.r(S)-a)/secs:.1f}, mode {m.r(0x023D9004)}, refresh {m.now}',p or '',flush=True)
if 'late' in T:
    m=M('bfny120',2,4,st); m.f(KEY['RIGHT'],n=120); m.codes(F); m.f(n=60); a=m.r(S); m.f(KEY['LEFT'],n=240); say('turned on in mid play, the heap already small',m,a,2)
if 'hz60' in T:
    o=M('bfny120',1,4,st); m=M('bfny120',1,4,st,F); same=0; a=m.r(S)
    for k,t in script('_*20 RIGHT*60 A*10 B*30 LEFT*60'): o.f(k,t); m.f(k,t); same+=(o.screens()==m.screens()).all()
    say('60 Hz display',m,a,3,f'{same} of 180 pictures equal to the original')
if 'back' in T:
    m=M('bfny120',2,4,st,F); m.f(n=60)
    for hz in (1,2,1,2): m.cfg=(hz,4); m.f(n=30*hz); a=m.r(S); t0=m.t; m.f(KEY['RIGHT'],n=60*hz); say(f'display changed to {60*hz} Hz',m,a,m.t-t0)
if 'pause' in T:
    for g in (3,5,9,14):
        r=[]
        for A in (0,1):
            n=1+A; m=M('bfny120',n,4,st,F if A else None); m.f(n=30*n)
            for _ in range(5): m.f(KEY['START'],n=3*n); m.f(n=g*n)
            m.f(n=30*n); a=m.r(S); m.f(n=30*n); r.append(((m.r(S)-a)*2,m.screens()))
        print(f'Start 5 times, {g} steps apart: steps a second original {r[0][0]}, codes {r[1][0]}, last picture',int((r[0][1]!=r[1][1]).sum()),'pixels apart',flush=True)
if 'boot' in T:
    m=M('bfny120',2,4,None,F); q=[]
    for i,(k,t) in enumerate(script('_*480 START*12 _*228 A*12 _*228 START*12 _*228 '+'A*9 _*51 '*22)):
        m.f(k,t,n=2)
        if i%120==0: q.append(m.screens())
    m.f(n=120); a=m.r(S); m.f(KEY['RIGHT'],n=120); say('from power-on, new game',m,a,1,f"mission {m.r(0x021614F4)} part {m.r(0x021614F8)}"); q.append(m.screens()); wm.sheet(q,'out/bfny120/boot.png',8,1)
