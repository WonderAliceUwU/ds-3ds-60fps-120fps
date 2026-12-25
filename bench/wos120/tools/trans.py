"""trans.py name: puts the memory of a DeSmuME state (out/<name>.ram ...) in WideMelon's core at the same idle point; saves st/<name>.mln"""
from lib import *
import re
n=sys.argv[1]; keep7=int(sys.argv[2],16) if len(sys.argv)>2 else 0x380000
m=M(1,4,'nav'); ram=np.frombuffer(open(f'../{n}.ram','rb').read(),'u1'); old=m.ram.copy()
m.ram[:keep7]=ram[:keep7]; m.dtcm[:]=np.frombuffer(open(f'../{n}.dtcm','rb').read(),'u1'); it=np.frombuffer(open(f'../{n}.itcm','rb').read(),'u1'); print('itcm same',(m.itcm==it).mean())
m.itcm[:]=it
if n[:2]=='r7': 
    Z=0x371000; w=m.ram.view('<u4')
    for i in range(400): w[(Z+12*i)//4]=0x02000000+Z+12*(i+1) if i<399 else 0; w[(Z+12*i)//4+1]=w[(Z+12*i)//4+2]=0
    m.itcm.view('<u4')[0x5758//4]=0x02000000+Z
m.ram[:0x111000]=old[:0x111000]
c=0
for f in ('codes.txt','old120.txt'):
    pass
import glob
A=set()
for p in glob.glob('../hist/*'):
    for l in open(p):
        q=l.split('#')[0].split()
        if len(q)==2 and q[0][0] in '012' and len(q[0])==8:
            a=int(q[0],16)&0x0FFFFFFC
            if a in A: continue
            A.add(a)
            if a>>24==2 and a<0x02300000: o=a-0x02000000; m.ram[o:o+4]=old[o:o+4]; c+=1
            if a>=0x02300000: m.ram[a-0x02000000:a-0x02000000+4]=0
if len(sys.argv)>3: a,b=(int(x,16) for x in sys.argv[3].split('-')); m.ram[a:b]=old[a:b]
print('restored',c); G=m.r(0x02145C5C)+0x18; g0=m.r(G)
m.w(0x02100BE0,0xE3A00000); m.w(0x02100BE4,0xE12FFF1E); m.save(n+'_t')
for i in range(300):
    m.f(0)
    if i in (3,30,100,200,299): print(i,(m.r(G)-g0),hex(int(m.regs()[15])), 'hp',m.r(0x022962B4)); m.shot(f'o/tr_{n}_{i}.png')
