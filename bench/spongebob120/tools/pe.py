from wm import *
from lst import listeners
m=M(1,2,"town"); m.f(0,n=3)
for l in listeners(m,0): print([hex(x) if isinstance(x,int) else x for x in l],[hex(m.r(l[0]+4*i)) for i in range(20)])
