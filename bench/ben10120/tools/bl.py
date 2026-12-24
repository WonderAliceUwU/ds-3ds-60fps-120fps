# who calls ADDR (thumb bl/blx, arm bl/blx, literal words), in arm9 and the ITCM
from wm import *
import sys,struct
m=M(1,1); m.load("n2")
segs=[(0x02000000,bytes(m.ram[:0x1d5cd8])),(0x01ff8000,bytes(m.itcm[:0x7cb0]))]
for t in sys.argv[1:]:
    t=int(t,16); o=[]
    for base,d in segs:
        h=np.frombuffer(d,'<u2'); w=np.frombuffer(d,'<u4')
        i=np.nonzero(((h[:-1]&0xf800)==0xf000)&((h[1:]&0xe800)==0xe800))[0]
        hi=(h[i].astype(np.int64)&0x7ff); hi=np.where(hi&0x400,hi-0x800,hi); pc=base+i*2+4
        tg=pc+(hi<<12)+((h[i+1].astype(np.int64)&0x7ff)<<1); x=(h[i+1]&0x1000)==0; tg=np.where(x,tg&~3,tg)
        o+=[f"t:{base+int(a)*2:x}" for a in i[tg==t]]
        a=w.astype(np.int64); op=(a>>24)&0xff; off=a&0xffffff; off=np.where(off&0x800000,off-0x1000000,off)<<2; at=base+np.arange(len(w))*4+8
        o+=[f"a:{base+int(j)*4:x}" for j in np.nonzero((((op&0xf)==0xb)|((op&0xf)==0xa))&(op<0xf0)&(at+off==t))[0]]
        o+=[f"ax:{base+int(j)*4:x}" for j in np.nonzero(((op&0xfe)==0xfa)&(at+off+((op&1)*2)==t))[0]]
        o+=[f"w:{base+int(j)*4:x}" for j in np.nonzero((a==t)|(a==t+1))[0]]
    print(hex(t),len(o),*o[:60])
