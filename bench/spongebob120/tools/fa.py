"""fa.py state seed steps: level changes per step of blends and master brightness in the original"""
import sys; src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
o=M(1,4,st,"heap.txt"); last=None; n=0; H={}
for s,po,ro in run(o,K,0):
    A,B=(int(ro[x:x+4].view("<u4")[0])-0x2000000 for x in (0x173620,0x17361C))
    v=[o.rh(0x400006C),o.rh(0x400106C)]
    for x in (A,B): v+=[int(q) for q in ro[x+0x10:x+0x20].view("<i4")] if 0<x<0x400000 else [0]*4
    if last and v!=last:
        d=tuple((i,b-a) for i,(a,b) in enumerate(zip(last,v)) if a!=b); H[d]=H.get(d,0)+1
        if n<14: print(s,v)
        n+=1
    last=v
print(sys.argv[1:3],sorted(H.items(),key=lambda x:-x[1])[:12])
