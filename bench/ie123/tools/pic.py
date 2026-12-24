# pic.py state n every out orig|patch game [touchspec "f:len[:x:y],..."]   (f, len in emulated VBlanks/mult units may be .5)
import sys,os; sys.path.insert(0,'.')
from ie import make_emu,settle,put_words
import even120, patch60 as P
from PIL import Image
st,n,ev,out,b,g=sys.argv[1:7]; ts=[tuple(map(float,x.split(':'))) for x in sys.argv[7].split(',')] if len(sys.argv)>7 and sys.argv[7] else []
m=int(os.environ.get('EMU3DS_VBLANK_MULT','1')); e=make_emu(st,new3ds=os.environ.get('OLD3DS')!='1'); 
if b=='patch': put_words(e,even120.words(g)); e.write(P.FLAG,0,4); e.write(P.FINE,0,4)
im=[]
for f in range(int(n)*m):
    t=f/m; e.touch=None
    for x in ts:
        if x[0]<=t<x[0]+x[1]: e.touch=(int(x[2]),int(x[3])) if len(x)>2 else (160,120)
    e.step(None)
    if t%int(ev)==0: e.screenshot(out+'_t.png'); im.append(Image.open(out+'_t.png').convert('RGB').resize((200,240)))
if os.environ.get('SAVE'): e.save_state(os.environ['SAVE'])
w=Image.new('RGB',(200*min(8,len(im)),240*((len(im)+7)//8)))
for i,x in enumerate(im): w.paste(x,(200*(i%8),240*(i//8)))
w.save(out+'.png'); print('ok',out,len(im))
