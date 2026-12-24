import sys,collections; from wm import *
m=M(1,1,'main'); m.f(0,n=30); 
mem_on(0x0400006c,0x04000070); mem_on(0x0400106c,0x04001070)
C=collections.Counter(); 
for i in range(260):
    m.f('A' if i<6 else 0); 
    for x in m.events(): C[(hex(x['pc']),hex(x['lr']),hex(x['addr']),int(x['line']))]+=1; L=x
print(C.most_common(8)); print(m.st(int(L['sp']),30))
