from wm import *
import collections,sys
for st in ('main','street','title'):
    m=M(1,1,st); m.f(0,n=30); exec_on(0x0208FD1C); C=collections.OrderedDict(); 
    for i in range(24):
        m.f('START' if 4<i<16 else 0)
        for x in m.events(): C.setdefault((hex(x['r3']),hex(x['r0'])),[]).append((int(x['r1'])>>8,int(x['r2'])>>8))
    exec_off()
    for k,v in C.items():
        if len(set(v))>1: print(st,k,v[:5], hex(m.r(int(k[0],16)+0x10)))
