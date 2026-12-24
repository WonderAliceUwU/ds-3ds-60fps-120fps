from wm import *
import sys, collections
m=M(1,1); m.load(sys.argv[1]); keys=sys.argv[2]
m.f(keys,n=30)
mem_on(0x04000400,0x04000600,1);mem_on(0x040000B0,0x040000E0,1)
for i in range(4):
    m.f(keys); e=m.events()
    print("frame",len(e),"lines",e['line'][0],e['line'][-1],"swap",[(int(x['line']),hex(x['pc']),hex(x['lr']),int(x['val'])) for x in e if x['addr']==0x04000540])
    c=collections.Counter((hex(x['pc']),hex(x['lr'])) for x in e if x['addr']<0x04000440 and x['addr']>=0x04000400)
    print(c.most_common(8), m.lag())
