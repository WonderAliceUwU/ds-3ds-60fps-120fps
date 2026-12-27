# cyc.py codes|- refresh arm9 state: ten trips in a row through one door, made to lead to the biggest areas; memory after each
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import heapw
c,ref,a9,st=sys.argv[1:5]; mm=M("spongebob120",refresh=int(ref),arm9=int(a9),sav="out/sb/rb.sav",state=st,codes=None if c=="-" else c)
m=mm.ram.view("<u4"); r=lambda a:int(m[(a-0x2000000)>>2]); lvl=lambda:mm.r(0x23af960)
wm.exec_on(0x20b79a4,0x20b79cc); t0=mm.t; tl=t0; l=mm.r(0x217116C); n=0; out=[]; pend=None; j=0; fails=0
while mm.t-t0<150 and n<10:
    ph=(mm.t-t0)%0.8; q=int((mm.t-t0)/0.8)%16
    k="LEFT" if q%2==0 and ph<.2+.05*(q%5) and q<8 else "RIGHT" if q%2==0 and ph<.2+.05*(q%5) else 0
    mm.f(k,(226,170) if .55<ph<.65 else None); fails+=len(wm.events()); x=mm.r(0x217116C)
    if x!=l:
        if mm.t-tl>0.4: n+=1; pend=mm.t+1.5
        tl=mm.t; l=x
    if mm.t-tl>10: out.append("STOPPED"); break
    if pend and mm.t>pend:
        pend=None; fr,us,e=heapw.blocks(r,0x21847c0); d=[mm.r(a) for a in range(mm.r(0x23af96c),mm.r(0x23af970),24)]; out.append(f"area {d[0] if d else '?'}: {sum(x[0] for x in fr)>>10}K")
print(c.split('/')[-1],"loads",n,"no memory",fails,*out,flush=True)
