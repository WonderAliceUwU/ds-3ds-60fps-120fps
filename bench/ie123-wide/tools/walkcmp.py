# walkcmp.py state tag "KEY*n,KEY*n" : raw pictures of a walk (one per VBlank) and md5 of the heap at the end, with MODD
import sys,os,hashlib,numpy as np
si,tag,scr=sys.argv[1:4]; sys.argv=['x','-*1','999999',tag,si]
src=open('out/wide/duo.py').read(); i=src.index("src=src.replace(\"if si"); exec("src=open('out/wide/cold.py').read()\n"+src[i:src.index("def on(")])
sys.path.insert(0,'out/wide'); import ov; os.environ.get('NATIVE') or ov.overlay(e)
from hz120 import steps
N={0xABBCF0:(0xE2800010,0xE2800040),0xABBCF4:(0xE3500E12,0xE3500E18)} if e.read(0xABBCF0) in(0xE2800010,0xE2800040) else {0xAF1A34:(0xE2800010,0xE2800040),0xAF1A38:(0xE3500E12,0xE3500E18)}
for x,(o,n) in N.items():
    assert e.read(x) in(o,n),hex(e.read(x)); e.write(x,n if tag.endswith('n') else o,4)
if os.environ.get('VT'):      # vertical limits: both runs have the wide sides, 'n' also -64..256
    b=0xABBCF0 if 0xABBCF0 in N else 0xAF1A34
    for x,o,n in ((b,0xE2800010,0xE2800040),(b+4,0xE3500E12,0xE3500E18)): e.write(x,n,4)
    assert e.read(b+0x10)==0xE3700020 and e.read(b+0x18)==0xE35000E0,(hex(e.read(b+0x10)),hex(e.read(b+0x18)))
    if tag.endswith('n'): e.write(b+0x10,0xE3700040,4); e.write(b+0x18,0xE3500C01,4)
out=[]; 
for k,t in steps(scr):
    e.touch=None; e.step(k); d,w,h,p=e.fb; a=np.frombuffer(d,np.uint8)[:p*h].reshape(h,-1)[:h//2].copy(); out.append(a)
np.save(f'out/wide/wk_{tag}.npy',np.stack(out)); print(tag,w,h,p,e.pixfmt)
np.save(f'out/wide/hp_{tag}.npy',np.frombuffer(b''.join(e.read_bytes(p,0x1000) for p in range(0x8000000,0x8A00000,0x1000) if e.host(p)),'<u4'))
print(tag,'ok')
