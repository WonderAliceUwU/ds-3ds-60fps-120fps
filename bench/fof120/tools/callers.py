import sys,collections; from wm import *
for st in sys.argv[1:]:
    m=M(1,1,st); m.f(0,n=30); exec_on(0x0208FD1C,0x0208FB54,0x020907EC,0x0209080C); m.f(0,n=3); e=m.events(); exec_off()
    C=collections.Counter((hex(x['pc']),hex(x['lr'])) for x in e); print(st,C.most_common(12))
