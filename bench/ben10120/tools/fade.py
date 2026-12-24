from play import *
for R in (1,2):
    o=[];p=None
    def cb(i,r,m):
        global p
        v=tuple(m.rh(a)&0xffff for a in(0x400006c,0x400106c,0x4000054,0x4001054))
        if v!=p: o.append(f"{i+r/R:g}:"+",".join("%x"%x for x in v)); p=v
    go(sys.argv[1],int(sys.argv[3]),int(sys.argv[2]),"menu" in sys.argv,R,cb); print("R",R,len(o)," ".join(o)[:1500])
