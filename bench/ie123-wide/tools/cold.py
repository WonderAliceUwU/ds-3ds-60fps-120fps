# cold.py "script" every tag [state_in] [state_out] : cold boot with mod120w as installed and a copy of the save
import sys,os,subprocess,glob; sys.path[:0]=['games3ds/ie123/notes','games3ds/tools']
os.environ.update(IE_HZ120='1',IE_INTERP120='1',IE_WIDE='1',IE_MOD_OUT=os.environ.get('MODD','fix120w'))
import build_mod as B
from emu3ds import Emu3DS,OPTIONS; from hz120 import steps
script,every,tag=sys.argv[1],int(sys.argv[2]),sys.argv[3]; si=sys.argv[4] if len(sys.argv)>4 else ''; so=sys.argv[5] if len(sys.argv)>5 else ''
sv='out/wide/sv_cold'+os.environ.get('SV',os.environ.get('MODD',''))+'/save'; U=f'{sv}/Azahar'
if not os.path.exists(U):
    os.makedirs(U)
    for d in('nand','sdmc','sysdata'): subprocess.run(['cp','-cR',f'out/ie123/save/Azahar/{d}',U+'/'])
    t=glob.glob(U+'/sdmc/Nintendo 3DS/*/*/title/00040000/000bb800'); print(t)
    subprocess.run(['cp','-R','out/wide/save_user/.',t[0]+'/data/'])
B.install(U)
e=Emu3DS('roms/Inazuma Eleven 1-2-3.3ds',options=dict(OPTIONS),savedir=sv,core=os.path.abspath(os.environ.get('CORE','out/wide/keep.dylib'))); e.run(1)
def anyrev(p):   # the same state with the revision of the core in use (bytes 12-31)
    import re,ctypes as C,lzma
    if not os.path.exists(p): p+='.xz'
    d=bytearray((lzma.open if p.endswith('.xz') else open)(p,'rb').read()); r=re.findall(rb'(?<![0-9a-f])[0-9a-f]{40}\0',open(e.core if hasattr(e,'core') else os.environ['CORE'],'rb').read())
    d[12:32]=bytes.fromhex(r[0][:40].decode()); assert e.lib.retro_unserialize(C.create_string_buffer(bytes(d),len(d)),len(d)),'state refused'
if si: anyrev(si)
if os.environ.get('CTO'):
    sys.path.insert(0,'out/wide'); import ov3; ov3.G=os.environ.get('HG','2'); ov3.to(e,os.environ.get('FROM','mod120wm'),os.environ['CTO'])
    import ctypes as C; n=e.lib.retro_serialize_size(); b=C.create_string_buffer(n); assert e.lib.retro_serialize(b,n) and e.lib.retro_unserialize(b,n)
def gt(t):      # a touch in the game's coordinates -> emu3ds': with the screens swapped the bottom one is 240 px higher (x -40..359)
    c=e.read(0x2B3AFC); on=any(v and -1<=c-v<=8 for v in (e.read(0x42FA0C),e.read(0x42F7AC)))
    return t and on and (t[0],t[1]-240) or t
S=steps(script)
for f in range(len(S)):
    k,_t=S[f]; e.touch=gt(_t)
    if f==len(S)-1 and os.environ.get('DD'): os.environ['DUMPD']='out/wide/dd.log'
    e.step(k)
    if f%every==every-1: e.screenshot(f'out/wide/full_{tag}_{f:05d}.png')
if so: e.save_state(so)
print('done',len(S))
