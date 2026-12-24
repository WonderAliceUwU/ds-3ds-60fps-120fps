import sys,json,os; sys.path.insert(0,'.')
st,n,tj,b,frm=sys.argv[1:6]; n=int(n); frm=int(frm); m=int(os.environ.get('EMU3DS_VBLANK_MULT','1'))
from ie import make_emu,settle,put_words,screens
import numpy as np
t=json.load(open(tj)); e=make_emu(st); settle(e)
import patch60 as P
if b=='patch':
    import even120
    put_words(e,even120.words('1')); e.write(0x42F5A0,0,4); e.write(P.FINE,0,4)
def L(x): return round(float(np.frombuffer(x,np.uint8).reshape(-1,4)[::97,:3].mean()),1)
M=0x0862210C; last=None; t0=None
for f in range(n*m):
    k=f//m; e.touch=tuple(t[k]) if k<len(t) and t[k] else None; e.step(None)
    if k<frm: continue
    a,c=screens(e)
    q=lambda p:(lambda o:hex(e.read(o))[2:] if o and e.host(o) else '-')(e.read(p))
    s=(e.read(P.FLAG),e.read(0x8609B80),L(a),L(c),q(0x15647EE0+0x2C),q(0x15647EE0+0x30),q(0x15647F58+0x2C),q(0x15647F58+0x30),e.read(P.MARM) if b=='patch' else 0)
    if s!=last:
        print(f/m,s)
        last=s
