# RAM words written between the start and the end of the draw (0x02040ce4 .. 0x020408b8)
from wm import *
import sys,collections
m=M(1,1); m.load(sys.argv[1]); m.f(sys.argv[2],n=int(sys.argv[3])); 
exec_on(0x02040ce4,0x020408b8,0x01ffe37e); mem_on(0x02000000,0x02400000,1); m.f(sys.argv[2]); m.events(); m.f(sys.argv[2]); m.f(sys.argv[2]); e=m.events()
i0=[i for i,x in enumerate(e) if x['kind']==0 and x['pc']==0x2040ce4]; i1=[i for i,x in enumerate(e) if x['kind']==0 and x['pc']==0x20408b8]
a=i0[0]; b=[i for i in i1 if i>a][0]; w=e[a+1:b]; print("draw lines",e['line'][a],e['line'][b],"writes",len(w))
c=collections.OrderedDict()
for x in w:
    if x['kind']: c.setdefault(int(x['addr'])&~0x3f,[]).append((int(x['pc']),int(x['lr'])))
rows=[]
for k_,v in sorted(c.items()):
    pcs=collections.Counter(p for p,_ in v).most_common(3); lr=collections.Counter(p for _,p in v).most_common(1)[0][0]
    rows.append((k_,len(v),[hex(p) for p,_ in pcs],hex(lr)))
for r in rows: print(hex(r[0]),r[1],*r[2],r[3])
