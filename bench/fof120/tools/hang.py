import sys; from wm import *; from tasks import tasks
m=M(0,4,'main','nofront.txt'); ims=[]
for i in range(480):
    m.f('A' if 60<=i<72 else 0)
    if i%24==0: ims.append(m.scr())
sheet(ims,S+'/o/hang.png',10)
r=m.regs(); print([hex(x) for x in r[:16]]); print(m.st(int(r[13]),80))
a=tasks(m); m.f(0,n=60); b={x[0]:x for x in tasks(m)}
print('runs',[(hex(x[2]),b[x[0]][4]-x[4]) for x in a if x[0] in b])
from PIL import Image; q=Image.open(S+'/o/hang.png'); q.resize((q.width//2,q.height//2)).save(S+'/o/hang.png')
