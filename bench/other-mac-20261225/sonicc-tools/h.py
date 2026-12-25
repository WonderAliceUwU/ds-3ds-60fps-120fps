"""h.py TAG SECS [--in STATE] [--keys K] [--shots a,b|every:N] [--save-state NAME] [--r 1|2] [--x 1|2|4] [--codes] [--watch..] [--dump..]"""
import sys,os,subprocess,argparse,glob
from PIL import Image,ImageDraw
S=os.path.dirname(os.path.abspath(__file__)); H=S+'/hb/host2'
p=argparse.ArgumentParser(); p.add_argument('tag');p.add_argument('secs',type=float)
p.add_argument('--in',dest='i');p.add_argument('--keys',default='');p.add_argument('--every',type=float);p.add_argument('--start',type=float,default=0)
p.add_argument('--out-state');p.add_argument('--r',default='1');p.add_argument('--x',default='1');p.add_argument('--codes',action='store_true')
p.add_argument('--watch');p.add_argument('--dump');p.add_argument('--rep');p.add_argument('--cols',type=int,default=8);p.add_argument('--scale',type=float,default=.5);p.add_argument('--quiet',action='store_true')
p.add_argument('--cf');p.add_argument('--sram');p.add_argument('--save');a=p.parse_args()
KEY=dict(A=1,B=2,SEL=4,ST=8,R=16,L=32,U=64,D=128,RT=256,LT=512,X=0x400,Y=0x800)
ks=[]
for k in a.keys.split():      # t:NAME:dur or t:x/y:dur  ; t1-t2+step:...  repeats
    t,m,*d=k.split(':'); d=float(d[0]) if d else .12
    if '/' in m: x,y=map(int,m.split('/')); m=0x80000000|x<<8|y
    else: m=sum(KEY[q] for q in m.split('+'))
    if '-' in t:
        r,st=t.split('@'); b,e=map(float,r.split('-')); st=float(st)
        while b<e: ks.append((b,m,d)); b+=st
    else: ks.append((float(t),m,d))
# host's mask: X,Y use bits 10,11 like SetKeyMask
ks=','.join('%.3f:%x:%.3f'%k for k in ks)
o=f'{S}/r/{a.tag}'
for f in glob.glob(o+'_*.ppm'): os.remove(f)
c=[H,os.path.abspath('roms/Sonic Chronicles - The Dark Brotherhood.nds'),'--secs',str(a.secs),'--out',o,'--keys',ks]
sh=[]
if a.every:
    t=a.start or a.every
    while t<a.secs-.01: sh.append('%.2f'%t); t+=a.every
    c+=['--shot',','.join(sh)]
if a.i: c+=['--state-in',f'{S}/{a.i}.st']
if a.out_state: c+=['--state-out',f'{S}/{a.out_state}.st']
if a.codes: c+=['--codes','games/sonicc/codes.txt']
if a.sram: c+=['--sram-out',a.sram]
if a.save: c+=['--save',a.save]
if a.cf: c+=['--codes',a.cf]
if a.watch: c+=['--watch',a.watch]
if a.dump: c+=['--dump',a.dump]
e=dict(os.environ,REFRESH=a.r,ARM9X=a.x); 
if a.rep: e['REP']=a.rep
r=subprocess.run(c,env=e,capture_output=True,text=True); open(o+'.log','w').write(r.stdout)
if not a.quiet: print('\n'.join(l for l in r.stdout.splitlines() if not l.startswith('W ')))
fs=sorted(glob.glob(o+'_*.ppm'),key=lambda f:float(f.split('_')[-1][:-4]))
if fs:
    w,h=int(256*a.scale),int(384*a.scale); n=len(fs); R=(n+a.cols-1)//a.cols
    im=Image.new('RGB',(min(n,a.cols)*w,R*(h+12)))
    d=ImageDraw.Draw(im)
    for i,f in enumerate(fs):
        x,y=i%a.cols*w,i//a.cols*(h+12); im.paste(Image.open(f).resize((w,h)),(x,y+12)); d.text((x+2,y),f.split('_')[-1][:-4],fill=(255,255,0))
    im.save(o+'.png')
