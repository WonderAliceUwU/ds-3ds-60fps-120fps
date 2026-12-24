from wm import *
import sys,collections
m=M(1,1); m.load(sys.argv[1]); keys=sys.argv[2]; m.f(keys,n=20); 
mem_on(0x021d21dc,0x021d29ec,1); m.f(keys); m.events(); m.f(keys); e=m.events()
c=collections.OrderedDict()
for x in e: c.setdefault((hex(x['pc']),hex(x['lr'])),[]).append((hex(x['addr']),hex(x['val'])))
for a,b in c.items(): print(a,len(b),b[:3])
