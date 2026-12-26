import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *
rf,a9,codes=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
mm=M("spongebob120",refresh=rf,arm9=a9,sav="",codes=codes); tap={20:"A",25:"A",30:"A",35:"A",40:"START",45:"A",50:"A"}; s=0; last=0; r=[]; seen=set()
for t in range(52*60):
    q=t//60
    for _ in range(2 if mm.now==2 else 1): mm.f(tap.get(q,0) if t%60<6 else 0,n=1); c=mm.r(0x217116C); s+=c!=last; last=c; seen.add(hash(mm.screens().tobytes()))
    if t%240==239: r.append(f"{s/4:.0f}/{len(seen)/4:.0f}"); s=0; seen=set()
print(sys.argv[1:],"rate",mm.now,*r)
h=[]
def f(pc,r): h.append(pc)
if r[-1].startswith("0"):
    mm.save("hang"+sys.argv[1]+sys.argv[2]); print("  D",[hex(mm.r(0x23DFC80+4*i)) for i in range(16)],"LIMIT",hex(mm.r(0x2171164)),hex(mm.r(0x217116C)))
