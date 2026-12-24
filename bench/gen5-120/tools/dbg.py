from ab import *
c=codefile(); m=M(2,int(sys.argv[1]),"title",c); m.f(n=40)
print(hex(m.r(0x021b9dd0)),hex(m.r(0x021b9dd4)),hex(m.r(0x020a8224)))
exec_on(0x02047964,0x02047970,0x02047990,0x020051A0,0x020051A4,0x021b9dd0,0x020115C0); mem_on(0x04000540,0x04000544,1)
m.f(n=4)
for e in m.events(): print(hex(int(e['pc'])),hex(int(e['lr'])),int(e['line']),hex(e['r0']),hex(e['r1']))
