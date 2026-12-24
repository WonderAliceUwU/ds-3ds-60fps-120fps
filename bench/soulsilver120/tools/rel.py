"""Battle intro: how far each group of sprites (platform, trainer) goes from one picture to the next; a group that
shakes shows several values in the same picture"""
from lk import *; from collections import Counter
for cf in ((1,4),(2,4)):
    m=M(*cf,"bi0",S+"/c.txt" if cf[0]==2 else None); prev=None; C=Counter(); bad=0; n=0; rd=np.zeros(64,"<i4"); bg=Counter(); pb=None
    while m.t<2.6:
        m.f(); o=m.oam[:0x400].view("<u2").reshape(128,4).copy(); L.wm_regs2d(m.p,rd.ctypes.data); b3=int(rd[8])
        if m.t>1.0:
            if prev is not None:
                by={}
                for i in range(128):
                    q,p=o[i],prev[i]
                    if (q[0]&0x300)==0x200 or q[2]!=p[2] or (p[0]&0x300)==0x200: continue
                    by.setdefault((int(q[2])>>12),set()).add(((int(q[1])-int(p[1])+256)&511)-256)
                k=tuple(sorted((a,tuple(sorted(v))) for a,v in by.items())); C[k]+=1; n+=1; bad+=any(len(v)>1 for v in by.values())
                bg[((b3-pb+256)&511)-256]+=1
            prev=o; pb=b3
    print(cf[0],"pictures",n,"with a palette group moving unevenly",bad,"| background",dict(bg)); [print("   ",v,k) for k,v in C.most_common(5)]
