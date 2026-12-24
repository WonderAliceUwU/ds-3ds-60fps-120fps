import struct,sys
from sp3 import *
R=open("w1.ram","rb").read(); w=lambda a:struct.unpack_from("<I",R,a-0x2000000)[0]
T=[(w(a+4),w(a+8)) for a in range(0x02054DEC,0x020551B0,28)]
ims=[]
for n in range(int(sys.argv[1]),int(sys.argv[2])):
    m=quitto(T[n][1],ov=T[n][0]); q=[]
    for i in range(5):
        m.f(0,n=150); q.append(rg(m))
        if i in(2,4): ims.append(m.scr())
    m.save("n%d"%n); d=0
    for i in range(30): p=m.scr(); m.f(0); d+=bool((m.scr()!=p).any())
    print(n,hex(T[n][1]),hex(m.r(0x022C5C80)),"moving",d,"memory",[x for x in q if x!="clean"][:1] or "clean",flush=True)
sheet(ims,f"sall{sys.argv[1]}.png",8)
