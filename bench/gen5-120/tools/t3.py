from wm import *
import collections
m=M(1,4); m.load("t2"); m.f(n=5)
exec_on(0x0204A664,0x02049AE4,0x020687DC); m.f(n=2)
c=collections.Counter((hex(int(e['pc'])),hex(int(e['lr']))) for e in m.events()); print(c.most_common(8)); exec_off()
l=[int(e['lr'])for e in m.events()]
import capstone
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB)
a=[int(k[0][1],16) for k in c.items() if k[0][0]=='0x204a664'][0]&~1
for i in md.disasm(bytes(m.ram[a-0x2000000-60:a-0x2000000+150]),a-60): print(hex(i.address),i.mnemonic,i.op_str)
m.save("title")
