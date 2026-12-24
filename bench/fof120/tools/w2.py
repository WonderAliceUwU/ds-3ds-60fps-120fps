from wm import *
m=M(1,1,'extras',None)
while m.t<1.6: m.f('B' if .5<=m.t<.6 else 0)
mem_on(0x2177bd0,0x2177bd4); m.lagx=0
x=None
while m.t<2.0:
    m.f(0); e=m.events()
    if len(e): x=e[0]; break
print(x); sp=int(x['sp']); print(hex(sp),m.st(sp,120))
i=(0x2177c00-0x2000000)//4; print([hex(v) for v in m.ram.view('<u4')[i-40:i+90].tolist()])
