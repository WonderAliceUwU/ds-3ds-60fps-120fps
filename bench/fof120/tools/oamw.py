import sys,collections; from wm import *
m=M(1,1,'main'); m.f(0,n=30); mem_on(0x07000000,0x07000800); m.f(0,n=9); e=m.events(); mem_off()
print(len(e),collections.Counter((hex(x['pc']),hex(x['lr']),int(x['kind']),int(x['line'])) for x in e).most_common(6))
# DMA? shadow in RAM equal to OAM
o=m.oam[:64].tobytes(); r=m.ram.tobytes(); i=r.find(o)
while i>=0: print('shadow A',hex(0x2000000+i)); i=r.find(o,i+4)
o=m.oam[0x400:0x420].tobytes(); i=r.find(o)
while i>=0: print('shadow B',hex(0x2000000+i)); i=r.find(o,i+4)
