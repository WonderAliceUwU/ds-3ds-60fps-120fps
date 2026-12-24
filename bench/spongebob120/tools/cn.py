import sys
sys.argv=["x","town","4","370"]; exec(open("mk.py").read().split("sm=lambda")[0])
m=M(1,2,"town","heap.txt"); exec_on(0x2070c50)
for n,(ks,t) in enumerate(K[:331]):
    l=m.r(0x217116C); c=0
    while m.r(0x217116C)==l and c<30:
        m.f(ks,t); c+=1; e=m.events()
        if len(e):
            p=int(e[0]["r0"]); a,b=m.r(p+12),m.r(p+16); print(n,hex(p),(b-a)//0x18,hex(m.r(int(e[0]["r2"]))))
            for x in range(a,b,0x18): print([hex(m.r(x+4*i)) for i in range(6)])
            sys.exit()
