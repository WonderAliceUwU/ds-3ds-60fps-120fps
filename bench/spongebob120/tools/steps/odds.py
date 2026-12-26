# odds.py gongs|sound|light 0|1 [seconds]: how often the three chances taken once in each step come up; 0 the original, 1 the codes
import sys; sys.path.insert(0,"bench/spongebob120/tools/steps"); from st import *; import random
what,new=sys.argv[1],int(sys.argv[2]); T=float(sys.argv[3]) if len(sys.argv)>3 else 40
st,site=dict(gongs=("lvJumboShrimpLevel",0x203bfec),sound=("lvPlanktonsLab",0x206721c),light=("lvMamaKrabsHouse",0x2177da8))[what]
mm=load(st,new)
if what=="light":                       # out of the house, to the area with the light
    R=random.Random(3)
    for i in range(660):
        if i%30==0: k=R.choice(["RIGHT","LEFT","RIGHT+B","Y","_","_","LEFT+B","_"])
        mm.f(k,n=mm.fr)
    assert mm.r(0x2177d9c)==0xEBFCAE7C,"not in the area with the light"
wm.exec_on(site); n=0; t=mm.t
while mm.t-t<T: mm.f(0,n=30); n+=len(wm.events())
print(what,("original",LAB)[new],n,"times in",round(mm.t-t),"s",flush=True)
