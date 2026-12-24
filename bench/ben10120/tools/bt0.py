# bt0.py R SECS: boot without buttons; seconds at which scenes change; sheet every 2 s
from exact import *
R=int(sys.argv[1]); n=int(sys.argv[2]); m=M(R,1 if R==1 else 4,codes=CO if R==2 else None); sc=[];sh=[];t=0;nx=0;st=0
while m.t<n:
    m.f(k("A") if len(sys.argv)>3 and int(m.t*2)%6==5 else 0)
    a=m.r(0x2001004); s=m.r(a+0x100) if a>>24==2 else 0; v=m.r(s) if s>>24==2 else 0
    if not sc or sc[-1][1]!=v: sc.append((m.t,v))
    if m.t>=nx: sh.append(m.scr()); nx+=n/24
print("R",R,[(round(a,2),hex(b)) for a,b in sc],"rate",m.now,"hz",hex(m.r(0x23c4400)))
sheet(sh,f"{S}/o/boot{R}.png",8)
