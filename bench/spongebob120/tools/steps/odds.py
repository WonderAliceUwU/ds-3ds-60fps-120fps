# odds.py gongs|sound|light codes|- [seconds]: how often the three chances taken once in each step come up; "-": the original.
# States n2lvX: lvX moved to the codes with conv2.py (a third argument after the seconds picks another prefix)
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
what,c=sys.argv[1:3]; T=float(sys.argv[3]) if len(sys.argv)>3 else 40; pre=sys.argv[4] if len(sys.argv)>4 else "n2"; new=c!="-"
st,roll,hit=dict(gongs=("lvJumboShrimpLevel",0x203bfe0,0x203bfec),sound=("lvPlanktonsLab",0x2067210,0x206721c),light=("lvMamaKrabsHouse",0x2177da0,0x2177da8))[what]
mm=M("spongebob120",refresh=2 if new else 1,arm9=4,sav="",state=pre+st if new else st,codes=c if new else "bench/spongebob120/tools/heap.txt"); fr=2 if new else 1; mm.f(0,n=8*fr)
if what=="light":                       # out of the house, to the area with the light
    R=random.Random(3)
    for i in range(660):
        if i%30==0: k=R.choice(["RIGHT","LEFT","RIGHT+B","Y","_","_","LEFT+B","_"])
        mm.f(k,n=fr)
    assert mm.r(0x2177d9c)==0xEBFCAE7C,"not in the area with the light"
wm.exec_on(roll,hit); n=[0,0]; t=mm.t
while mm.t-t<T:
    mm.f(0,n=30)
    for e in wm.events(): n[int(e["pc"])==hit]+=1
print(what.ljust(6),c.split("/")[-1].ljust(10),n[0],"chances taken,",n[1],"came up in",round(mm.t-t),"s",flush=True)
