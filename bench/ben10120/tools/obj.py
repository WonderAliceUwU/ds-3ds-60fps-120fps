from wm import *
import sys
m=M(1,1)
for st in ("map","n2","title"):
    m.load(st); o=m.r(0x02001004); v=m.r(o)
    print(st,"app",hex(o),"vt",hex(v),{hex(k):hex(m.r(v+k)) for k in(8,0xc,0x2c,0x70,0xa8,0xac,0xb0)}, "scenes",hex(m.r(o+0x100)),hex(m.r(o+0x104)),m.r(o+0xf8)&0xffff,"st",m.r(o+0xc8))
    s=m.r(o+0x100)
    if s:
        print("  scene vt",hex(m.r(s)),"7c:",hex(m.r(s+0x7c)),"80:",hex(m.r(s+0x80)),"84:",hex(m.r(s+0x84)))
        for k in(0x7c,0x80,0x84):
            q=m.r(s+k)
            if q: vv=m.r(q); print("   ",hex(k),hex(vv),{hex(j):hex(m.r(vv+j)) for j in(0xc,0x10,0x2c,0xac,0xb0,0xb4,0xb8)})
