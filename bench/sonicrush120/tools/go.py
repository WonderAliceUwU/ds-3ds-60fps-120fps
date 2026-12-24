"""go.py first last: start each scene of the game's list from the map and photograph it"""
import struct,sys
from wm import *
R=open("w1.ram","rb").read(); w=lambda a:struct.unpack_from("<I",R,a-0x2000000)[0]
T=[(w(a+4),w(a+8)) for a in range(0x02054DEC,0x020551B0,28)]
ims=[]
for n in range(int(sys.argv[1]),int(sys.argv[2])):
    m=M(1,2,state="map"); m.f(0,n=5); m.w(0x02087CBC,T[n][0]); m.w(0x02087CB0,T[n][1])
    try:
        m.f(0,n=240); a=m.scr(); m.f(0,n=300); b=m.scr(); d=0
        for i in range(60):
            p=m.scr(); m.f(0); d+=bool((m.scr()!=p).any())
        ims+=[a,b]; print(n,hex(T[n][1]),"overlay word",hex(m.r(0x022C5C80)),"moving frames of 60:",d,"regs",hex(m.r(0x027FFC3C)),flush=True); m.save("sc%d"%n)
    except Exception as e: print(n,"ERR",e)
sheet(ims,f"go{sys.argv[1]}.png",6)
