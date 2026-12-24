from ab import *
c=S+"/%s_all.txt"%G; m=M(2,4,"field",c); m.f(n=60); KEY["RST"]=0x30C; print(m.now)
o=[]
for i in range(40): m.f("RST"); o.append((m.now,m.r(0x04FFFA80),m.r(0x023CE000)))
for i in range(300): m.f(); o.append((m.now,m.r(0x04FFFA80),m.r(0x023CE000)))
print(G,"refresh by picture",[(i,o[i]) for i in range(len(o)) if i==0 or o[i]!=o[i-1]]); print(hex(m.regs()[15]))
