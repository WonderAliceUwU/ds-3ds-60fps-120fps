"""evolution: Rare Candy put in the bag, the function that names the evolution answers one always; state ev0 at the moment it is asked"""
from lk import *
m=M(1,4,"badges8")
for a in (0x227ecc4,0x236d248,0x238d268): m.w(a,50|5<<16)
# ldr r1,[sp]; cmp r1,#0; beq; movs r0,#4; str r0,[r1]; movs r0,#160; bx lr
c=[0x9900,0x2900,0xd001,0x2004,0x6008,0x20a0,0x4770,0x46c0]
for i in range(0,8,2): m.w(0x02076B94+2*i,c[i]|c[i+1]<<16)
exec_on(0x02076B94); m.events(); g=keyfn(sys.argv[1]); ims=[]; nx=0; sv=0
while m.t<float(sys.argv[2]):
    m.f(*g(m.t))
    for e in m.events():
        print("asked",round(m.t,2),hex(e["lr"])); 
        if not sv and "s" in sys.argv: m.save(S+"/st/ev0.mln"); sv=1
    if m.t>=nx: ims.append(m.scr()); nx+=float(sys.argv[3])
sheet(ims,"o/evo.png",10)
