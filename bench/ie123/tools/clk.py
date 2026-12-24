# clk.py state n touches orig|patch game off frm: every VBlank from frm: clock, engine delta, FLAG, FINE, process, updates
import sys,os,json; sys.path.insert(0,'.')
st,n,tj,b,game,off,frm=sys.argv[1:8]; n=int(n);off=int(off);frm=int(frm); m=int(os.environ.get('EMU3DS_VBLANK_MULT','1'))
import fidelity, even120, patch60 as P
W=even120.words(game) if b=='patch' else {}
from ie import make_emu,put_words,settle
e=make_emu(st); put_words(e,W)
if W: e.write(P.FINE,0,4); e.write(P.FINE+8,0,4)
t=json.load(open(tj)); G=fidelity.A[game]
D=0x8609B80 if game=='1' else 0x8566468; last=None
for f in range(n*m):
    k=max(0,f+off)//(2*m)*2; e.touch=tuple(t[k]) if k<len(t) and t[k] else None; e.step(None)
    if f/m<frm: continue
    s=(e.read_bytes(G['clk'],4).hex(),e.read(D),e.read(P.FLAG),e.read(P.FINE),e.read_bytes(G['proc']+0xC,2).hex())
    if s!=last: print(f/m,*s); last=s
