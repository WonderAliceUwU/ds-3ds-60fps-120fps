# bottom screen every 6/60 s after the last A: strip.py state out script skip [patch]
import sys,os; sys.path.insert(0,'.')
from ie import make_emu,put_words
from hz120 import steps
from PIL import Image
m=int(os.environ.get('EMU3DS_VBLANK_MULT','1')); S=os.environ['S']; out=sys.argv[2]; e=make_emu(sys.argv[1],new3ds=True); im=[]
if 'patch' in sys.argv:
    import even120; put_words(e,even120.words('2'))
for n,(k,t) in enumerate(steps(sys.argv[3])):
    for _ in range(m): e.touch=t; e.step(k)
    if n>=int(sys.argv[4]) and n%5==0: e.screenshot(S+f'/{out}_t.png'); im.append(Image.open(S+f'/{out}_t.png').convert('RGB').crop((0,240,400,480)).resize((150,90)))
w=Image.new('RGB',(1500,90*((len(im)+9)//10)))
for i,q in enumerate(im): w.paste(q,(150*(i%10),90*(i//10)))
w.save(S+f'/{out}.png'); print(len(im))
