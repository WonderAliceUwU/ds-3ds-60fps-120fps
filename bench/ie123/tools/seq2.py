import sys,json,os,struct; sys.path.insert(0,'.')
import numpy as np
b=sys.argv[1]; m=int(os.environ.get('EMU3DS_VBLANK_MULT','1')); n=int(sys.argv[2]); stop=int(sys.argv[4])
import even120
W=even120.words('2') if b=='patch' else {}
from ie import make_emu,settle,put_words
import gpulog
e=make_emu(os.environ['S']+'/c_ie2_s01b.st'); settle(e); put_words(e,W); e.write(0x42F5A0,0,4)
V={0xc184a8,0xc179e4,0xc17e88,0xc16e8c}
def mgr():
    for bb in range(0x15640000,0x15680000,0x10000):
        if not e.host(bb): continue
        a=np.frombuffer(e.read_bytes(bb,0x10000),np.uint32)
        for i in np.nonzero(a==0x15657764)[0]:
            yield bb+4*int(i)
M=0x8571DF0+0x24; o=[]; last=None; pm=None; ch=0; T=[]
for f in range(n*m):
    k=f//m
    e.touch=(160,120) if 30<k<stop and k%40<4 else None; e.step('A' if 30<k<stop and k%40 in (20,21,22) else None)
    if k==30 and f%m==0: print('ptrs',[hex(x) for x in mgr()])
    s=[]
    for i in range(0x30):
        w=e.read_bytes(M+0x4C*i,0x4C)
        if w[1]: s.append((i,w[0],w[1],w[5],*struct.unpack_from('<2i',w,12)))
    x=[]
    for p in (0x15656E2C-0,):
        pass
    c=tuple(s)
    if c!=last: o.append((f/m,repr(c))); last=c
json.dump(o,open(sys.argv[3],'w')); print(b,len(o))
