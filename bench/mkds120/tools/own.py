import sys,struct,collections
from path import S
def load(f): return open(f,"rb").read()
class O:
    def __init__(s,f):
        d=s.d=load(f); w=s.w=lambda a: struct.unpack_from("<I",d,a-0x2000000)[0] if 0x2000000<=a<0x2400000 else 0
        s.r=[]
        dr=w(0x217ACF8)
        for i in range(8): s.r.append((dr+i*0x5a8,0x5a8,"drv"))
        m=w(0x217B4D0); n=w(m+4)&0xffff; l=w(m)
        for i in range(n):
            o=w(l+4*i); s.r.append((o,0x300 if i==n-1 else 0,f"mobj{w(o+0)&0xffff:X}/{i}"))
        ps=sorted(x[0] for x in s.r if x[2][0]=='m')
        s.r=[(a,(min([p for p in ps if p>a]+[a+0x400])-a if t[0]=='m' else z),t) for a,z,t in s.r]
        s.r=[(a,min(z,0x400) if t[0]=='m' else z,t) for a,z,t in s.r]
        s.r.append((w(0x217AA4C),0x270,"cam")); s.r.append((w(0x217AA34),0x40,"rstate"))
        for lit in (0x208b8bc,0x208b8c0): 
            mm=w(w(lit))
            if mm: s.r.append((mm,0x9000,"spl"))
    def __call__(s,a):
        for b,z,t in s.r:
            if b<=a<b+z: return t,a-b
        return None,a
