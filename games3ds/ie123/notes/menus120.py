"""How often a menu's pictures change and when each one first appears, original against a build (both screens).
    EMU3DS_VBLANK_MULT=1|2 [OLD3DS=1] menus120.py <state> <n60> "<keys>" orig|patch <game> <out.json>
Keys as in hz120.steps. Same first appearances (constant offset) = same speed; more distinct pictures = smoother. The bench's
heartbeat pixel (bottom screen, row 360) is left out."""
import sys,os,json,hashlib; sys.path.insert(0,'.')
st,n,ks,b,game,out=sys.argv[1:7]; n=int(n); m=int(os.environ.get('EMU3DS_VBLANK_MULT','1'))
import even120
W=even120.words(game) if b=='patch' else {}
from ie import make_emu,settle,put_words,screens
from hz120 import steps
e=make_emu(st,new3ds=os.environ.get('OLD3DS')!='1'); settle(e); put_words(e,W)
MV=[[],[]]; K=steps(ks); seen=[{},{}]; o=[[],[]]; ch=[0,0]; last=[0,0]; fl={}
sh=[int(x) for x in os.environ.get('SHOT','').split(',') if x]
for f in range(n*m):
    k=f//m; kk,e.touch=K[min(k,len(K)-1)]; e.step(kk)
    v=e.read(0x42F5A0); fl[v]=fl.get(v,0)+1
    for i,x in enumerate(screens(e)):
        h=hashlib.md5(x if i==0 else x[:359*4]+x[361*4:]).hexdigest()[:8]
        if h!=last[i]: MV[i].append(f/m); ch[i]+=1; last[i]=h
        if h not in seen[i]: seen[i][h]=1; o[i].append((f/m,h))
    if k in sh and f%m==0: e.screenshot(f'{out}_{k}.png')
json.dump(o+MV,open(out,'w')); print(out,'changes top/bottom',ch,'distinct',[len(x) for x in o],'asked',fl)
