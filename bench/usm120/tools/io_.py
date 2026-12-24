import sys,os; sys.path.insert(0,'games/usm120/notes'); os.environ.setdefault('HOST','out/host/b/host')
import host_scenes as h, numpy as np, glob
from PIL import Image
IO=np.dtype([('t','<u4'),('g','<u4'),('now','<u4'),('vc','<u4'),('due','<u4'),('per','<u4'),('lim','<u4'),('st','<u4'),('A','<i4',48),('AB','<i4',48),('oam','<u4',(256,2)),('pal','<u2',1024),('vram','<u4',41)])
F=['DispCnt']+[f'BG{i}CNT' for i in range(4)]+[x for i in range(4) for x in(f'BG{i}X',f'BG{i}Y')]+[x+str(i) for i in(2,3) for x in('PA','PB','PC','PD','RX','RY')]+['W0a','W0b','W0c','W0d','W1a','W1b','W1c','W1d','WI0','WI1','WO','WOB','BLDCNT','EVA','EVB','EVY','BRIGHT','MosBx','MosBy','MosOx','MosOy','POW','-']
VR=[f'{b}{k}' for b,n in zip('ABCDEFGHI',(8,8,8,8,4,1,1,2,1)) for k in range(n)]
def rec(tag,secs,*a,codes=None,arm9='1',refresh=None,io0=0,shots=None):
    p=f'{h.OUT}/{tag}.io'
    x=list(a)+['--io',p,'--io0',str(io0)]
    if shots is not None: x+=['--shot',','.join(f'{s:.2f}' for s in shots)]
    h.host(tag,secs,*x,codes=codes,arm9=arm9,refresh=refresh); d=np.fromfile(p,IO); os.remove(p); return d
def sheet(tag,out,w=8,scale=.6):
    f=sorted(glob.glob(f'{h.OUT}/{tag}_*.ppm'),key=lambda n:float(n.split('_')[-1][:-4])); W,H=int(256*scale),int(384*scale)
    I=Image.new('RGB',(W*w,H*((len(f)+w-1)//w)))
    for i,n in enumerate(f): I.paste(Image.open(n).resize((W-2,H-2)),(W*(i%w),H*(i//w))); os.remove(n)
    I.save(out)
def summary(d,seg=1.0):
    t0=d['t'][0]/1e6
    for s in np.arange(t0,d['t'][-1]/1e6,seg):
        x=d[(d['t']>=s*1e6)&(d['t']<(s+seg)*1e6)]
        if len(x)<3: continue
        o=[]
        for e,n in (('A','A'),('AB','B')):
            c=(x[e][1:]!=x[e][:-1]).sum(0); o+=[f'{n}.{F[i]}:{c[i]}' for i in np.nonzero(c)[0]]
        c=(x['oam'][1:]!=x['oam'][:-1]).any(2); o.append(f"oamA:{c[:,:128].any(1).sum()} oamB:{c[:,128:].any(1).sum()}")
        c=(x['pal'][1:]!=x['pal'][:-1]).reshape(-1,4,256).any(2).sum(0); o.append('pal'+str(list(map(int,c))))
        c=(x['vram'][1:]!=x['vram'][:-1]).sum(0); o.append('vram '+' '.join(f'{VR[i]}:{c[i]}' for i in np.nonzero(c)[0]))
        print(f"{s:5.1f} n{len(x)} hz{int(x['now'].max())*60} steps{int(x['g'][-1])-int(x['g'][0])}"," ".join(o))
