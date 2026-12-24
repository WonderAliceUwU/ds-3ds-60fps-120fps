"""who.py state@t lo hi kinds : who touches"""
import sys,collections; from play import *
s,t=(sys.argv[1].split('@')+['0.1'])[:2]; m=M(1,1,s,'vx.txt'); run(m,[],float(t)); mem_on(int(sys.argv[2],16),int(sys.argv[3],16),int(sys.argv[4])); L.wm_evclr(); c=collections.Counter()
for i in range(30):
    m.f()
    for x in m.events(): c[(hex(x['addr']),hex(x['pc']),hex(x['lr']),int(x['kind']),hex(x['val']))]+=1
for k,v in c.most_common(14): print(k,v)
