import sys;sys.path.insert(0,'out')
import ramcmp as r,struct,os
K="18:10:900,48:1:6,69:1:6,90:1:6,111:1:6,132:1:6,153:1:6,174:1:6,195:1:6,216:1:6,237:1:6,60:2:6,138:2:6,216:2:6"
D=[95,96,97,98,99,100,101,102,103,104,105,106,107,108]
for v,a in (('o','4'),('x','4'),('x','3')):
    r.run('L2',K,'2.2',','.join(map(str,D)),'pc',v,a); print(v,a)
    for d in D:
        n=f'out/usm/pc{v}_g{d}.ram';b=open(n,'rb').read();R=struct.unpack_from('<16I',b,0x404000); os.remove(n)
        w=lambda x:struct.unpack_from('<I',b,x-0x2000000)[0]
        print(d,'pc',hex(R[15]),'vb',w(0x2145c24),'rect',[struct.unpack_from('<i',b,0x246d7c+4*i)[0] for i in range(4)],'mode/due',w(0x20a3004) if v=='x' else '')
