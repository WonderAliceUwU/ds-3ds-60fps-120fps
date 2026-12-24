import sys,exact; from exact import *
N=sys.argv[1]; NS=[int(x) for x in sys.argv[2].split(',')]; exact.G0=g0(h.SCENES[N][0])
with T(3) as p: R=list(p.map(one,[(N,n,None,'1','1') for n in NS]+[(N,n,'out/new.txt','4','0') for n in NS]))
k=len(NS)
for q,n in enumerate(NS):
    d=np.nonzero(R[q]!=R[q+k])[0]; d=d[((d<0xA1B00//4)|(d>=0xA77C0//4))&(d<0x3C0000//4)&(d>0x9000)]
    print(n,len(d),[f"{0x2000000+4*x:X}:{R[q][x]:X}/{R[q+k][x]:X}" for x in d[:60]])
