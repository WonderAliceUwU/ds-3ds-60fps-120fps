from ab import *
c=codefile(); m=M(2,4,"title",c); m.f(n=40)
exec_on(0x023DE700,0x023DE704,0x023DE708,0x02047a60,0x0206EB7C,0x020115c0)
m.f(n=2)
last=None
for e in m.events():
    x=(hex(int(e['pc'])),hex(int(e['lr'])))
    if x!=last: print(x,int(e['line']),hex(e['r0']),hex(e['r1']),hex(m.r(int(e['r1']))))
    last=x
