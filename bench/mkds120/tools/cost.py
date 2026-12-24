# half-way pictures shown per step; and free time: scanlines left before the VBlank when the half-way picture is ready
import sys,re;sys.path.insert(0,'tools');sys.path.insert(0,'games/mkds120/notes')
from wm import *; import numpy as np, subprocess
S='<temp>/'
st,ver,x=sys.argv[1],sys.argv[2],int(sys.argv[3]); secs=int(sys.argv[4]) if len(sys.argv)>4 else 40
m=M('mkds120',2,x,st,True if ver=='new' else S+'old.txt'); m.f(n=10)
# RENDER from its call, SCREENS and the swap by their place in the code
def bl(a):
    w=m.r(a); o=w&0xffffff; o-=(o>>23)<<24; return a+8+4*o
R=bl(0x0203A378); sw=[R+4*i for i in range(400) if m.r(R+4*i)==0xE59F0000 or 1]
# instruction after the wait: `ldr r12,=0x020AE824` call = the half-way picture will be shown
import itertools
exec_on(0x0203A378,0x0214A9D0,0x0200C894,0x020AE824)
line=[];steps=half=0;cur=None
for i in range(secs*120):
    m.f(['A','A+RIGHT','A+R+RIGHT','A+LEFT','A+R+LEFT'][i//70%5])
    for e in events():
        pc=int(e['pc']); lr=int(e['lr'])
        if pc==0x0203A378: steps+=1
        elif pc==0x020AE824 and 0x021D0600<=lr<0x021D1800: half+=1; line.append(int(e['line']))
l=np.array(line) if line else np.zeros(1)
print(f'{st:22} {ver} x{x} steps {steps} half-way {half} skipped {steps-half}  ready at line median {np.median(l):.0f} 99% {np.percentile(l,99):.0f} max {l.max()}')
