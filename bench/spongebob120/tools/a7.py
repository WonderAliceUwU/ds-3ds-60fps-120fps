import sys; from wm import *
m=M(1,2,sys.argv[1]); m.f("LEFT",n=8)
exec_on(0x20bdde4,0x2055158,0x20c0944,0x209be40,0x20a5ab4,0x20a5a98,0x20b57b8,0x20c2e20,0x20b5eb4,0x20be590,0x20c2a6c,0x200084c,0x2000840,0x2000834,0x20c0e60,0x20c1d48)
mem_on(0x040000B0,0x040000E0,1); mem_on(0x0400006C,0x04000070,1); mem_on(0x04001060,0x04001070,1);mem_on(0x04000000,0x04000060,1);mem_on(0x04001000,0x04001060,1);mem_on(0x05000000,0x05000800,1); mem_on(0x07000000,0x07000800,1)
for i in range(4):
    m.f("LEFT")
    for e in m.events():
        a=int(e['addr'])
        if a and 0x4000000<=a<0x4000060 and '-v' not in sys.argv: continue
        if a and 0x4001000<=a<0x4001060 and '-v' not in sys.argv: continue
        if a and a in(0x40000c8,0x40000cc,0x40000d0) : continue
        print(i,e['line'],hex(e['pc']),hex(e['lr']),hex(a),hex(e['val']) if a else hex(e['r0']))
