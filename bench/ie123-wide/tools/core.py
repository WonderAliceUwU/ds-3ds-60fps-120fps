# core.py state tag wide(0/1) script shots [new3ds] : the wide-field core (software renderer), no game patch. State converted to its revision
import sys,os,lzma,subprocess; sys.path[:0]=['games3ds/ie123/notes','games3ds/tools','out/wide']
A='../azahar-rf-wide-field'
st,tag,w,script,shots=sys.argv[1:6]; n3=len(sys.argv)>6
sv=f'out/wide/sv_{tag}/save'; md=f'{sv}/Azahar/load/mods/00040000000BB800'; os.makedirs(md,exist_ok=True)
if not os.path.exists(f'{sv}/Azahar/sdmc'):
    for d in ('nand','sdmc','sysdata'): subprocess.run(['cp','-cR',f'out/ie123/save/Azahar/{d}',f'{sv}/Azahar/'],check=False)
if w=='1': open(md+'/widescreen.txt','w').write('field = bottom\n')
from emu3ds import Emu3DS,OPTIONS; from hz120 import steps; from wide import crop
o=dict(OPTIONS); o.update({'citra_is_new_3ds':'New 3DS'} if n3 else {})
e=Emu3DS('roms/Inazuma Eleven 1-2-3.3ds',options=o,savedir=sv,core=os.path.abspath('out/wide/core/bin/Release/azahar_libretro.dylib')); e.run(1)
p=st if os.path.exists(st) else st+'.xz'; b=bytearray((lzma.open if p.endswith('.xz') else open)(p,'rb').read()); i=b.find(b'CST\x1b')
b[i+12:i+32]=bytes.fromhex(open('out/wide/rev').read().strip()); q=f'out/wide/sv_{tag}/in.st'; open(q,'wb').write(b); e.load_state(q)
from wide import FN,K
if e.host(FN) and e.read(FN)!=0xe92d4010: e.write(K,1.0)   # a state of the game-side prototype: off
S=steps(script); sh=[int(x) for x in shots.split(',')]
for f in range(max(sh)+1):
    k,e.touch=S[min(f,len(S)-1)]; e.step(k)
    if f in sh: crop(e).save(f'out/wide/{tag}_{f}.png'); e.screenshot(f'out/wide/{tag}_{f}_both.png')
print(tag,'ok')

import hashlib; print(tag,'heap',hashlib.md5(b''.join(e.read_bytes(p,0x1000) for p in range(0x08000000,0x08A00000,0x1000) if e.host(p))).hexdigest())
