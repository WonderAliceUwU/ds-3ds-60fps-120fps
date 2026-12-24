from wm import *
def listeners(m,ev):
    t=m.r(0x2170edc); head=t+ev*12; n=m.r(head); L=[]
    for _ in range(120):
        o=n-4
        if not 0x2000000<=n<0x2400000: break
        vt=m.r(o)
        if not 0x2000000<=vt<0x2200000: break
        f=m.r(vt+8); w=[m.r(o+4*i) for i in range(9)]
        # ends if this is sentinel
        d=''
        if f in (0x20be438,0x2056550,0x20c066c,0x209d540,0x20c31d8,0x20bf114,0x208f4bc,0x20c02f4) or True:
            ob=w[7]
            if 0x2000000<=ob<0x2400000 and ((w[6]&1)==0 and 0x1ff8000<=w[5]<0x2200000 or (w[6]&1 and w[5]<0x400)):
                fn=w[5] if not w[6]&1 else m.r(m.r(ob+(w[6]>>1))+w[5]); d=f"-> {fn:07x}(obj {ob:07x} vt {m.r(ob):07x})"
        L.append((o,vt,f,w[4]>>16,w[4]&0xffff,d)); n=m.r(o+4)
        if n==0: break
    return L
if __name__=="__main__":
    import sys
    for st in sys.argv[1:]:
        m=M(1,2,st); m.f(0,n=3)
        for ev in(0x10,0x13,0x14):
            print(st,hex(ev))
            for o,vt,f,off,pr,d in listeners(m,ev): print("  %07x vt %07x f %07x off %d pri %04x %s"%(o,vt,f,off,pr,d))
