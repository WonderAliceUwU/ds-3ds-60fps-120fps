import sys;sys.path.insert(0,'out')
import ramcmp as r,struct,os
K="18:10:900,48:1:6,69:1:6,90:1:6,111:1:6,132:1:6,153:1:6,174:1:6,195:1:6,216:1:6,237:1:6,60:2:6,138:2:6,216:2:6"
for v,a in (('o','4'),('x','4')):
    r.run('L2',K,'2.2','105,106,107','pc',v,a); print(v,a)
    for d in (105,106,107):
        n=f'out/usm/pc{v}_g{d}.ram';b=open(n,'rb').read();os.remove(n)
        print(d,[hex(q) for q in struct.unpack_from('<10I',b,0x14814c)], [hex(q) for q in struct.unpack_from('<30I',b,0x402df0)] if d==106 else '')
