"""The same buttons in the original and in a build: every picture kept small, then compared by content.

    tour.py <state> <name> "<hz120 script>" [patch] [--save st]   EMU3DS_VBLANK_MULT=1 original, 2 with "patch" for the 120 build
    tour.py --cmp <name> [every]   pictures of the original without a match within 12/60 s, new pictures per second, sheet"""
import sys,os,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
S=os.environ.get('S') or os.path.abspath(__file__+'/../../../../out/ie123/hz120'); from PIL import Image
if sys.argv[1]=='--cmp':
    n=sys.argv[2]; a=np.load(S+f'/tr_{n}o.npy').astype(int); b=np.load(S+f'/tr_{n}n.npy').astype(int); m=len(b)//len(a); bad=[]
    for f in range(0,len(a),3):
        lo,hi=max(0,(f-12)*m),min(len(b),(f+13)*m); d=np.abs(b[lo:hi]-a[f]).max(-1)
        c=(d>48).reshape(hi-lo,-1).mean(1); k=int(c.argmin()); 
        if c[k]>0.004: bad.append((f,round(float(c[k])*100,1)))
    new=lambda q,m:[int((np.abs(q[i+1:i+60*m+1]-q[i:i+60*m][:len(q[i+1:i+60*m+1])]).max(-1)>24).reshape(len(q[i+1:i+60*m+1]),-1).any(1).sum()) for i in range(0,len(q)-1,60*m)]
    print(n,'pictures of the original without a match within 12/60 s:',len(bad),'of',len(range(0,len(a),3)),bad[:14]); print('  new/s',new(a,1),new(b,m))
    idx=[f for f in range(0,len(a),int(sys.argv[3]) if len(sys.argv)>3 else 60)]
    W=Image.new('RGB',(12*101,(len(idx)+11)//12*250))
    for i,f in enumerate(idx):
        W.paste(Image.fromarray(np.concatenate([a[f],b[f*m]]).astype(np.uint8)),(i%12*101,i//12*250))
    W.save(S+f'/tr_{n}.png'); sys.exit()
from ie import make_emu,put_words
from hz120 import steps
m=int(os.environ['EMU3DS_VBLANK_MULT']); e=make_emu(sys.argv[1]); p='patch' in sys.argv
if p:
    import even120; put_words(e,even120.words(os.environ.get('GAME','3')))
o=[]
for k,t in steps(sys.argv[3]):
    for _ in range(m):
        e.touch=t; e.step(k); d,w,h,pp=e.fb
        o.append(np.frombuffer(d,np.uint8).reshape(h,pp)[2::4,8:w*4].reshape(-1,w-2,4)[:,::4,2::-1][:,:100].copy())
np.save(S+f'/tr_{sys.argv[2]}{"n" if p else "o"}.npy',np.array(o))
if '--save' in sys.argv: e.touch=None; e.save_state(sys.argv[sys.argv.index('--save')+1])
