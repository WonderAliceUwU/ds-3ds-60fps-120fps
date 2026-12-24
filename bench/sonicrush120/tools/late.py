"""late.py state seed frames: steps without their picture in between, old codes against new (WAITVB runs once in them, twice in the rest)"""
from wm import *
from scan import rk
import sys,random
z,seed,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
def wait_addr(path):   # the pool-independent start of WAITVB: ldr r1 / ldr r0,[r1] / bic r0,#1 / str
    w={}
    for l in open(path):
        q=l.split("#")[0].split()
        if len(q)==2 and q[0][0]=="0": w[int(q[0],16)]=int(q[1],16)
    for a in w:
        if w.get(a+4)==0xE5910000 and w.get(a+8)==0xE3C00001 and w.get(a+12)==0xE5810000: return a
def go(path,a):
    A=wait_addr(path); assert A
    m=M(0,a,state=z,codes=path); exec_on(0x02000BAC,A); r=random.Random(seed); L.wm_evclr(); ev=[]
    for i in range(N):
        if i%40==0:key=rk(r,0)
        m.f(key); ev+=[int(x) for x in m.events()["pc"]]
    exec_off(); c=[]; n=0
    for x in ev:
        if x&~7==0x02000BA8: c.append(n); n=0   # tolerate pipeline offset
        else: n+=1
    return len(c)-1,sum(x<2 for x in c[1:])
out=[]
for a in (1,2,4): out.append("x%d "%a+" -> ".join("%d/%d"%go(p,a)[::-1] for p in ("old_codes.txt","repo/games/sonicrush120/codes.txt")))
print(z,"seed",seed,"steps without half picture:","  ".join(out))
