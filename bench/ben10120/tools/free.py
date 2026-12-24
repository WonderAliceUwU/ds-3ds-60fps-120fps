from wm import *
import sys
reg=[(0x02200000,0x02400000)]
z=None
for st in ("title","map","n1","n2"):
    m=M(1,1,state=st); a=m.ram[0x1d0000:0x400000].view('<u4').copy(); b=(a==0); z=b if z is None else z&b
i=0;n=len(z)
while i<n:
    if z[i]:
        j=i
        while j<n and z[j]: j+=1
        if j-i>0x400: print(hex(0x021d0000+i*4),hex(0x021d0000+j*4),hex((j-i)*4))
        i=j
    else: i+=1
