# ramdiff.py A.ram B.ram : words that differ, grouped, with owner names
import sys,struct,numpy as np
a=np.frombuffer(open(sys.argv[1],"rb").read(),"<u4");b=np.frombuffer(open(sys.argv[2],"rb").read(),"<u4")
w=lambda x:int(a[(x-0x2000000)>>2])
rs=w(0x217AA34);print("step",w(rs+4),int(b[(rs+4-0x2000000)>>2]))
drv=w(0x217ACF8);cam=w(0x217AA4C);ms=w(0x217B4D0)
mo={};n=w(ms+4)&0xffff;L=[w(w(ms)+4*i) for i in range(n)]
def own(x):
    if 0x21D0600<=x<0x21DA300: return None
    if drv<=x<drv+8*0x5a8: return f"drv{(x-drv)//0x5a8}+{(x-drv)%0x5a8:X}"
    if cam<=x<cam+0x270: return f"cam+{x-cam:X}"
    c=[p for p in L if p<=x<p+0x200]
    if c: p=max(c);return f"mobj{w(p)&0xffff:X}@{p:X}+{x-p:X}"
    return f"{x&~0xff:08X}"
g={}
for i in np.nonzero(a!=b)[0]:
    x=0x2000000+4*int(i);o=own(x)
    if o: g.setdefault(o,[]).append((x,int(a[i]),int(b[i])))
print("groups",len(g))
for k,v in list(g.items())[:int(sys.argv[3]) if len(sys.argv)>3 else 60]: print(f"{k:24} n={len(v):4} {v[0][0]:08X}: {v[0][1]:08X} {v[0][2]:08X}")
