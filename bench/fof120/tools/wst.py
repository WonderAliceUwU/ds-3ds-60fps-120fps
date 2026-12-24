from wm import *
m=M(1,1,'extras',None)
while m.t<1.6: m.f('B' if .5<=m.t<.6 else 0)
mem_on(0x2177cc8,0x2177ccc); m.lagx=0
import collections; x=None
while m.t<2.0:
    m.f(0); e=m.events()
    if len(e): x=e[0]; break
print(hex(x["pc"]),hex(x["lr"])); sp=int(x["sp"]); print([hex(m.r(sp+4*i)) for i in range(60)])

d=np.frombuffer(bytes(m.dtcm),'<u4'); o=(sp&0x3fff)//4; print([hex(v) for v in d[o:o+110].tolist() if 0x2000000<=v<0x2100000])
