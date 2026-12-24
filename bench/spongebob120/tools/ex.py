"""ex.py state seed steps [tag]: random walk with the patch; a state and a picture after each load; heap low; hangs"""
import sys, random; from t import *
st,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=random.Random(seed*77); m=M(2,4,st,C); ims=[m.scr()]; n=0; since=0; last=m.r(0x217116C); slow=0; loads=0; d=0; log=[]
D0=0x23C4000; pic=[0,0,0]; lows=[]; shown=[0]
def tick():
    pic[0]+=1
    if pic[0]%120==0:                               # refreshes with a picture in between, per second: 90 of 120 when all is well
        v=m.r(D0+14*4); lows.append((n,v-shown[0])); shown[0]=v
def step(ks,t=None):
    global last,slow,loads
    c=0
    while True:
        m.f(ks,t); c+=1; tick(); l=m.r(0x217116C)
        if l!=last: last=l; break
        if c>1500: print("HANG at",n,log[-5:]); m.save(f"hang{seed}"); sheet(ims,f"o/ex{seed}.png",8); sys.exit()
    return c
wait=0
while n<N:
    c=r.random(); a=[]
    if c<.6: a=[(k(r.choice(["UP","DOWN","LEFT","RIGHT","UP+LEFT","UP+RIGHT","DOWN+LEFT","DOWN+RIGHT"])+r.choice(["","","+B"])),None)]*r.randint(10,50)
    elif c<.92: a=[(k(r.choice("ABXYAAB")),None)]*3+[(0,None)]*5
    else: a=[(0,(r.choice([232,60,128,100]),r.choice([30,95,160,60])))]*4+[(0,None)]*6
    for x in a:
        f=step(*x); n+=1
        if f>30: wait=25; loads+=1; log.append((n,f))
        if wait:
            wait-=1
            if not wait: ims.append(m.scr()); m.save(f"ex{seed}_{len(ims)-1}")
    if n//600!=(n-len(a))//600: ims.append(m.scr())
print("in-between per second",sorted(lows[1:],key=lambda x:x[1])[:8],"median",sorted(x[1] for x in lows)[len(lows)//2]); print(sys.argv[1:4],"loads",log,"D",[int(x) for x in m.ram[D+52:D+60].view("<u4")]); sheet(ims[:32],f"o/ex{seed}.png",8)
