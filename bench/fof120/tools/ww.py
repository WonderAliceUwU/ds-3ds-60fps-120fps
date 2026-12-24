import sys; from wm import *
A=int(sys.argv[1],16); n=int(sys.argv[2],16)
for c,z in ((None,1),('nofront.txt',4)):
    m=M(0 if c else 1,z,'extras',c); 
    while m.t<1.2: m.f('B' if .5<=m.t<.6 else 0)
    mem_on(A,A+n,2) if False else mem_on(A,A+n); k=0; last=None
    while m.t<2.3 and k<90:
        m.f(0)
        for x in m.events():
            t=(hex(x['pc']),hex(x['lr']),hex(x['addr']),hex(x['val']) if 'val' in x.dtype.names else '')
            if t!=last: print(c,'%.3f'%m.t,*t); k+=1
            last=t
    mem_off(); print(m.st(int(m.regs()[13]),4))
    i=(A-0x2000000)//4; w=m.ram.view('<i4'); print([hex(x&0xffffffff) for x in w[i-60:i+20].tolist()])
