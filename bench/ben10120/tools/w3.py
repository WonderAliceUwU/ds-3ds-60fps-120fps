from wm import *
import sys, collections
m=M(1,1); m.load(sys.argv[1]); keys=sys.argv[2]
m.f(keys,n=30)
mem_on(0x04000400,0x04000600,1)
m.f(keys); e=m.events()
print(len(e)); c=collections.OrderedDict()
last=None
for x in e:
    k=(hex(x['pc']),hex(x['lr']),hex(x['addr']))
    if k!=last: 
        if last: print(first,*last,n,hex(v))
        last=k; n=0; first=x['line']; v=x['val']
    n+=1
print(first,*last,n)
