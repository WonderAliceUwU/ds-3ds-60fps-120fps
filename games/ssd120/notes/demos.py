"""Pause, abilities, two demos (one repeated), out, and back to play: original above, codes below, steps and pictures a second.

    python games/ssd120/notes/demos.py        picture: out/ssd120/demos.png

The codes once stopped the game here (Spider-Man not made yet, data abort at 0x020A8254)."""
import os

from PIL import Image

from play_stats import COUNTER, ROOT, keys
from wm import M

T = ROOT + "/out/ssd120/t.png"
ims=[]
for c in (0,1):
    m=M('ssd120',refresh=1+c,arm9=4,state=ROOT+'/out/ssd120/st/a1.mln',codes=ROOT+'/games/ssd120/codes.txt' if c else None); m.f(n=20*(1+c)); im=[]; out=[]
    def p(k,w,shot=1):
        s=m.r(COUNTER); n=0; o=None
        for i in range(4+w):
            for _ in range(1+c):
                m.f(keys(k) if k and i<4 else 0); q=m.screens()[0].tobytes(); n+=q!=o; o=q
        out.append('%s %d/%d'%(k or '-',(m.r(COUNTER)-s)*60/(4+w),n*60/(4+w)))
        m.shot(T); im.append(Image.open(T).convert('RGB').resize((112,168)))
    for k,w in (('START',60),('A',90),('A',90),('',120),('SELECT',90),('',60),('START',90),('DOWN',20),('A',90),('',60),('START',90),('B',60),('START',90),('RIGHT',60),('RIGHT+B',60)): p(k,w)
    print(c,'steps/pictures a second:',' | '.join(out),flush=True)
    o=Image.new('RGB',(112*len(im),168))
    for j,x in enumerate(im): o.paste(x,(112*j,0))
    ims.append(o)
o=Image.new('RGB',(ims[0].width,336)); o.paste(ims[0],(0,0)); o.paste(ims[1],(0,168)); o.save('out/ssd120/demos.png')
os.remove(T)
