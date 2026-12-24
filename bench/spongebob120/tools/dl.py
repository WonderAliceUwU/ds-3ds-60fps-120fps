import sys; from wm import *; from gx import parse; from collections import Counter
m=M(1,2,sys.argv[1]); m.f("LEFT",n=int(sys.argv[2]) if len(sys.argv)>2 else 12)
o=m.r(0x2171168); print(hex(o),[hex(m.r(o+4*i)) for i in range(13)])
exec_on(0x1fff2e8); m.f("LEFT",n=4); 
for e in m.events(): 
    print(hex(e['r0']),hex(e['r1']),hex(e['r2']),hex(e['r3']),hex(e['lr']),e['line'])
    a=int(e['r1'])-0x2000000;n=int(e['r2'])
w=m.ram[a:a+n].view('<u4'); L=parse(w); print(len(w),len(L),L[-1]); c=Counter(hex(x[1]) for x in L); print(c)
seq=[]
for p,op,v in L[:200]:
    if op in(0x23,0x24,0x25,0x26,0x27,0x28,0x22,0x20,0x21): 
        seq.append('v'); continue
    if seq: print(' ',len(seq),'verts etc'); seq=[]
    print(p,hex(op),[hex(x) for x in v])
