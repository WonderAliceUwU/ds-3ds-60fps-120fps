import sys,collections; from wm import *
m=M(1,1,'main'); m.f(0,n=30); m.f('A',n=6); m.f(0,n=66)
mem_on(0x214f6f0,0x214f820); m.f(0,n=3); e=m.events(); mem_off(); C=collections.OrderedDict()
for x in e: C.setdefault((hex(x['pc']),hex(x['lr'])),[]).append(hex(x['addr']-0x214f6f4))
for k,v in C.items(): print(k,len(v),v[:14])
x=e[-1]; print(m.st(int(x['sp']),60)); print([hex(m.r(0x214f6f4+4*i)) for i in range(76)])
