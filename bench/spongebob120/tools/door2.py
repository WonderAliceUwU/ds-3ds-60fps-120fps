import sys; sys.path.insert(0,"tools")
from wm import M
C="bench/spongebob120/tools/heap.txt"
if sys.argv[1]=="prep":
    m=M("spongebob120",refresh=1,arm9=4,sav="",state="ball",codes=C); m.f("LEFT",n=96)
    for k in range(9): m.f("LEFT+B",n=14); m.f("LEFT",n=26)
    m.save("predoor"); m.shot("out/sb/pre.png"); p=0x23af960
    for x in range(m.r(p+12),m.r(p+16),24): print([hex(m.r(x+i)) for i in range(0,24,4)])
    sys.exit()
for a in sys.argv[1:]:
    n,i=a.split(":"); m=M("spongebob120",refresh=1,arm9=4,sav="",state="predoor",codes=C)
    p=0x23af960; e=[x for x in range(m.r(p+12),m.r(p+16),24) if m.r(x+8)==4][0]; m.w(e+8,int(i)); m.w(e+12,0); m.w(e+16,0)
    F=(0x206cee0,0x206cee4,0x206c244,0x206c248); old=[m.r(x) for x in F]
    for x,v in zip(F,(0xE3A00000,0xE12FFF1E,0xE3A00001,0xE12FFF1E)): m.w(x,v)
    t0=m.t; res="no load"; j=0
    while m.t-t0<16:
        l=m.r(0x217116C); c=0; j+=1
        k="LEFT+B" if j%20<7 else "LEFT"
        while m.r(0x217116C)==l and c<900: m.f(k,(226,160) if j%30>24 else None); c+=1
        if c>25 and j>8: res="loaded" if c<900 else "stopped"; break
    for x,v in zip(F,old): m.w(x,v)
    m.f(0,n=240); m.save("lv"+n); m.shot(f"out/sb/lv{n}.png"); print(n,res,round(m.t-t0,1),flush=True)
