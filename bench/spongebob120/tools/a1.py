import sys; from wm import *; from collections import Counter
st=sys.argv[1]; m=M(1,2,st); m.f(0,n=10)
mem_on(0x04000540,0x04000544,1); mem_on(0x04000208,0x0400020C,1);mem_on(0x04000130,0x04000132,3); mem_on(0x04000010,0x04000060,1); mem_on(0x04001000,0x04001060,1); mem_on(0x04000304,0x04000306,3); mem_on(0x04000180,0x04000184,1);mem_on(0x0400006C,0x04000070,1)
m.f("LEFT",n=8); e=m.events()
if len(sys.argv)>2:
    for x in e:
        if x['addr']>>4!=0x400020: print(hex(x['pc']),hex(x['lr']),hex(x['addr']),hex(x['val']),x['kind'],x['line'])
c=Counter((hex(x['pc']),hex(x['addr']),int(x['kind'])) for x in e)
for q,n in sorted(c.items()): print(q,n)
