import sys;sys.path.insert(0,'tools')
from ds import Emu
import struct,math
e=Emu('roms/Ultimate Spiderman.nds')
R=e.read
def test(st,keys,n,pre=4):
    e.load_state(f'games/usm/states/{st}.dst'); ins=set()
    e.on_exec(0x1fff448,lambda m: ins.add(m.regs()['r10']) if m.read(m.regs()['r9']) else None)
    e.run(pre); e.on_exec(0x1fff448,None)
    for i in sorted(ins):
        e.load_state(f'games/usm/states/{st}.dst'); last=None;out=[];bad=set()
        e.run(pre)
        for f in range(n):
            e.run(1,[(k[0]-f,k[1],k[2]) for k in keys])
            idx=R(i+0x88); p=R(i+(1-idx)*0x14); 
            if not p: out.append('-');continue
            c=R(p); rp=R(p+4); 
            M=[tuple(R(rp+0x28*k+4*j,'s32') for j in range(10)) for k in range(c)]
            if last:
                a=0
                for x,y in zip(M,last):
                    
                    if abs(sum(u*u for u in x[1:])/4096**2-3)>.05 or abs(sum(u*u for u in y[1:])/4096**2-3)>.05: bad.add(x[0]);continue
                    t=sum(u*v for u,v in zip(x[1:],y[1:]))/4096**2; a=max(a,math.degrees(math.acos(max(-1,min(1,(t-1)/2)))))
                out.append(round(a,1))
            last=M
        print(st,hex(i),c if p else 0,sorted(bad),out)
test(*{'1':('1',[(0,60,'RIGHT')],16),'2':('1',[(0,60,'B')],16),'3':('3',[(0,60,'RIGHT')],16),'4':('4',[(10,8,'Y'),(20,8,'Y')],30)}[sys.argv[1]])
