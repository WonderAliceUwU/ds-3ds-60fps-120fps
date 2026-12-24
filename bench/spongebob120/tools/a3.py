import sys; from wm import *
from collections import Counter
m=M(1,2,sys.argv[1]); m.f(0,n=10); c=Counter()
import ctypes
for i in range(40):
    m.f("LEFT")
    r=m.regs(); print(i,hex(r[15]),hex(r[14]),hex(r[13]),hex(r[16]) if len(r)>16 else '',m.st(int(r[13]),60)[:14]) if i<4 else 0
