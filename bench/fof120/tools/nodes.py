import sys,collections; from wm import *
m=M(1,1,sys.argv[1]); m.f(0,n=30)
exec_on(0x0208F190); m.f(0,n=3); e=m.events(); exec_off(); print([(hex(x['pc']),hex(x['lr']),hex(x['r0']),int(x['line'])) for x in e])
ms=sorted({int(x['r0']) for x in e})
for g in ms: mem_on(g+0x448,g+0x450)
m.f(0,n=6); e=m.events(); mem_off(); print(collections.Counter((hex(x['pc']),hex(x['lr'])) for x in e).most_common(12))
for g in ms:
    print(hex(g),[hex(m.r(g+0x448+4*i)) for i in range(4)],'n',m.rh(g+0x1260),m.rh(g+0x1262),'affine',m.r(g+0x1258)&0xffff,hex(m.r(g+0x1050)))
    for l in range(2):
        p=m.r(g+0x448+4*l);k=0
        while p and k<40: print(l,hex(p),' '.join('%08X'%m.r(p+4*i) for i in range(8)));p=m.r(p);k+=1
