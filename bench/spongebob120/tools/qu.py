"""qu.py state seed steps: what the copy queue takes to video memory: address, bytes, how many steps; fade levels"""
import sys; src=open("mk.py").read().split("sm=lambda")[0]; exec(src)
o=M(1,4,st,"heap.txt"); H={}; F=[]
u=lambda r,a:int(r[a&0x3FFFFF:(a&0x3FFFFF)+4].view("<u4")[0])
for s,po,ro in run(o,K,0):
    q=u(ro,0x173574)
    n=u(ro,q+0x18BC) if q else 0
    pal=False
    for i in range(min(n,512)):
        a,b,c=(u(ro,q+0xBC+i*12+4*j) for j in range(3)); 
        if 0x05000000<=b<0x05001000: pal=True
        key=(hex(b) if b<0x06000000 or b>=0x07000000 else hex(b&~0xFFFF),c if c<0x1000 else ">1000"); H[key]=H.get(key,0)+1
    f=[(int(ro[x+0x18-0x2000000:x+0x20-0x2000000].view("<i4")[0]),int(ro[x+0x1c-0x2000000:x+0x20-0x2000000].view("<i4")[0]),int(ro[x+0x28-0x2000000])) for x in FO if ro[x+0x14-0x2000000]] if (FO:=[0x23a15e8,0x23a1614]) else []
    if (f or pal) and len(F)<40: F.append((s,f,pal))
print(sys.argv[1:3],{k:v for k,v in sorted(H.items(),key=lambda x:-x[1])[:24]}); print(F)
