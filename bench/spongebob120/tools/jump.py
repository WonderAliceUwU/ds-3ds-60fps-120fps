"""jump.py i...: the way back into the first room, with the room's entry of the level table (020F70xx: name, factory, overlay) taken from entry i.
Saves st/lvI.mln made with the original at x2; jump.py alone prints the table."""
import sys; from t import *; import random, struct
d=open("../../spongebob120/arm9.bin","rb").read(); w=lambda a:struct.unpack_from("<I",d,a-0x2000000)[0]
s=lambda a:d[a-0x2000000:a-0x2000000+40].split(b"\0")[0].decode("latin1") if 0x20f6000<=a<0x20f8000 else ""
a=0x20f70f4
while s(w(a-12)) and 0x2000000<w(a-8)<0x2200000: a-=12
T=[]
while s(w(a)) and 0x2000000<w(a+4)<0x2200000: T.append((a,s(w(a)),w(a+4),w(a+8))); a+=12
if len(sys.argv)<2:
    for i,t in enumerate(T): print(i,hex(t[0]),t[1],hex(t[2]),hex(t[3]))
    sys.exit()
src=open("mk.py").read().split("sm=lambda")[0]; av=sys.argv[1:]; sys.argv=["x","town","4","370"]; exec(src)
room=next(t for t in T if "Shady" in t[1] or "Retire" in t[1] or "Rest" in t[1])
for i in map(int,av):
    m=M(1,2,"town","heap.txt"); m.w(room[0]+4,T[i][2]); m.w(room[0]+8,T[i][3]); ok=True; q=0
    for ks,t in K:
        l=m.r(0x217116C); c=0
        while m.r(0x217116C)==l and c<1200: m.f(ks,t); c+=1
        if c>=1200: ok=False; break
        if c>25: q=1; break
    m.f(0,None,160); m.save(f"lv{i}"); m.shot(f"o/lv{i}.png"); print(i,T[i][1],("loaded" if q else "no load") if ok else "stopped",m.r(0x217116C)-l)
