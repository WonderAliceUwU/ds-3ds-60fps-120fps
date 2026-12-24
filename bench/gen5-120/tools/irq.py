from wm import *
import collections
m=M(1,1,"menu"); 
print("irq handler VBlank:",hex(m.sp(0x027E0000)), [hex(int(x)) for x in m.dtcm[0:0].view('<u4')])
# who writes OAM, master bright, palettes; per scene
for st,key in (("menu","DOWN"),("field","X"),("xmenu","A")):
    m.load(st)
    mem_on(0x07000000,0x07000800,1); mem_on(0x0400006C,0x04000070,1); mem_on(0x0400106C,0x04001070,1); mem_on(0x040000B0,0x040000E0,1)
    m.f(key,n=6); m.f(n=40)
    c=collections.Counter((hex(int(e['pc'])),hex(int(e['lr'])),hex(int(e['addr'])>>4<<4),'V' if e['line']>=192 else 'd') for e in m.events())
    print(st); [print("  ",k,v) for k,v in c.most_common(16)]
    mem_off()
    # OAM = shadow?
    a=m.oam; s=m.ram[0x146CC8:0x146CC8+0x940]; print("oam same", (a[:0x400]!=s[:0x400]).sum(), (a[0x400:]!=s[0x540:0x940]).sum())
