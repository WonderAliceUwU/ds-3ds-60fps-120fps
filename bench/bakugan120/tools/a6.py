from wm import *
import collections,sys
# who writes graphics registers, and DMA3D sources: python a6.py state frames [touch]
st=sys.argv[1]; n=int(sys.argv[2])
m=M(1,1,st); m.f(n=2)
mem_on(0x04000000,0x04000070); mem_on(0x04000400,0x04000600); mem_on(0x04001000,0x04001070); mem_on(0x040000B0,0x040000E0); m.f(n=n)
e=m.events(); g=collections.defaultdict(list)
for x in e:
    a=int(x['addr']); 
    if 0x4000400<=a<0x4000440: a=0x4000400
    g[(int(x['pc']),a if a<0x4000400 or a>0x4001000 or a in(0x4000400,0x4000540) else a)].append((int(x['line']),int(x['val']),int(x['lr'])))
for (p,a),v in sorted(g.items()):
    print(hex(p),hex(a),'x%d'%len(v),'lines %d-%d'%(min(q[0] for q in v),max(q[0] for q in v)),'val',hex(v[0][1]),hex(v[-1][1]),'lr',[hex(k) for k,_ in collections.Counter(q[2] for q in v).most_common(4)])
