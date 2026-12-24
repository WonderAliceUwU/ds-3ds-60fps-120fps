# diff2.py STATE STEPS SEED: which heap blocks (size, first word) and statics differ, first step, number of words; without draw buffers and sound
from exact import *
def blocks(w):
    # walk SDK heap: used list
    o={}
    for h in (0x02244BB8+4,0x02244BB8+8,0x02244BB8):
        pass
    a=0x02244BE0
    rd=lambda x:int(w[(x-0x2000000)>>2])
    while a<0x023c2000:
        s=rd(a+8)
        if s==0 or s&3 or a+s>0x023db000: break
        o[a]=s; a+=s
    return o
st,n,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); CO2=CO
keys=script(seed,n); LIM=0x3c2000//4; ref=[]
run(st,keys,1,1,None,lambda i,m:ref.append(m.ram.view('<u4')[:LIM].copy()))
noise=np.zeros(LIM,bool)
def c4(i,m):
    if i<len(ref): noise.__ior__(m.ram.view('<u4')[:LIM]!=ref[i])
run(st,keys,1,4,None,c4)
import bisect
g={}
def cp(i,m):
    if i>=len(ref): return
    w=m.ram.view('<u4')[:LIM]; d=np.nonzero((w!=ref[i])&~noise)[0]*4+0x2000000
    d=d[~((d>=0x21d1e00)&(d<0x21d8800))&~((d>=0x2000e00)&(d<0x2001100))]
    b=blocks(ref[i]); ks=sorted(b)
    for a in d:
        a=int(a); j=bisect.bisect(ks,a)-1
        if j>=0 and a<ks[j]+b[ks[j]]: key=(ks[j],b[ks[j]],int(ref[i][(ks[j]-0x2000000)//4+4]) )
        else: key=(a&~0xff,0,0)
        e=g.setdefault(key,[i,set(),0,(a,int(ref[i][(a-0x2000000)//4]),int(w[(a-0x2000000)//4]))]); e[1].add((a-key[0])); e[2]+=1
    if i==len(ref)-1: print("last step",i,"words",len(d))
m,fr=run(st,keys,2,4,CO2,cp)
print("==",st,seed,"frames",fr,"steps",len(ref)); SKIP=(0x223a000,0x223d400)
g={q:e for q,e in g.items() if not(SKIP[0]<=q[0]<SKIP[1]) and q[1]!=0x240 and q[0] not in(0x217f600,0x2018000,0x20ccb00)}
for q,e in sorted(g.items(),key=lambda x:x[1][0]): print(hex(q[0]),hex(q[1]),hex(q[2]),"first",e[0],"words",len(e[1]),"times",e[2],"off",[hex(x) for x in sorted(e[1])[:8]],"ex",[hex(x) for x in e[3]])
