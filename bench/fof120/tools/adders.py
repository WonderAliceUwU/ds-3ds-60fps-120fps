import sys,collections; from wm import *
for st in sys.argv[1:]:
    m=M(1,1,st); m.f(0,n=30); g=0x2131cf8
    mem_on(g+0x1260,g+0x1261);mem_on(g+0x1262,g+0x1264);mem_on(0x2132fc4+0x1260,0x2132fc4+0x1264); m.f(0,n=3); e=m.events(); mem_off()
    C=collections.Counter()
    for x in e: C[(hex(x['pc']),hex(x['lr']))]+=1
    print(st,C.most_common(10))
    if len(e): x=e[-3]; print(m.st(int(x['sp']),60))
