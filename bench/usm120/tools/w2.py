import sys; sys.path.insert(0,'out'); from act import *
KEY='0:10:102,114:1:6,144:10:36'
if not os.path.exists(h.OUT+'/thug.mln'): h.host('mk',3.25,'--state-in',h.OUT+'/lev3.mln','--gkeys',KEY,'--state-out',h.OUT+'/thug.mln',arm9='2')
V={'up':'4:800:114,60:40:30','upA':'4:800:114,60:40:30,62:1:8','upB':'4:800:114,60:40:30,62:2:8','upY':'4:800:50,60:800:8,60:40:30','left':'4:800:114,60:20:30','down':'4:800:114,60:80:30','right':'4:800:114,60:10:30','nothing':'4:800:114','late':'4:800:190,130:40:30','upHit':'4:800:80,60:40:20,90:20:20,112:1:6,125:1:6,138:1:6',
 'air':'2:2:12,14:800:114,60:40:30','airUp':'2:2:20,24:800:100,34:40:40','web2':'4:800:114,60:40:30,150:20:10,170:800:114,230:40:30'}
from w8 import wk
V.update({f'r{i}':wk(i,420) for i in range(24)})
P=0x2334c10; I0=0x233531c; PL=0x2294970
C={'orig':(None,'2',None),'old':('out/old.txt','2',None),'new':('out/new.txt','2',None),'new1':('out/new.txt','1',None),'new4':('out/new.txt','4',None)}
def traj(v,c='orig',n=5.5,shot=False):
    codes,a,_=C[c]; tag=f'w2{v}{c}'; mo=f'{h.OUT}/{tag}.mem'
    ex=['--shot',','.join(f'{x:.2f}' for x in np.linspace(1,4.3,18))] if shot else []
    h.host(tag,n,'--state-in',h.OUT+'/thug.mln','--gkeys',V[v],'--mem',f'{I0:x}:d0,{PL:x}:d0','--memout',mo,*ex,codes=codes,arm9=a)
    D=np.fromfile(mo,dtype=[('t','<u4'),('g','<u4'),('q','<u4'),('T','<i4',52),('P','<i4',52)]); os.remove(mo)
    if shot: sheet(tag,f'out/usm/{tag}.png',18,.45)
    return D
def pos(D,k): # newest matrix: +0x8c = next index
    X=D[k]; i=1-(X[:,0x23]&1); return np.array([X[r,10+12*i[r]+9:10+12*i[r]+12] for r in range(len(X))])
if __name__=='__main__':
    with T(4) as p: R=dict(zip(V,p.map(lambda v:traj(v,shot=True),V)))
    for v,D in R.items():
        g=D['g'].astype(int)-int(D['g'][0]); q=pos(D,'T'); pl=pos(D,'P')
        s=[int(np.argmax(g>=x)) for x in range(0,301,15)]
        print(f'{v:8s} dx',[int(q[i,0]-pl[i,0]) for i in s]); print(f'{"":8s} h ',[int(q[i,2]-q[0,2]) for i in s],'max',int(q[:,2].max()-q[0,2]))
    Image.fromarray(np.vstack([np.array(Image.open(f'out/usm/w2{v}orig.png'))[:86] for v in V])).save('out/usm/w2.png')
