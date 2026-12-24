from wm import *
import sys
# dual4.py state skip_s : two-screen 3D: really new pictures per screen (colour depth of the capture ignored), and each against the original's
st,t0=sys.argv[1],float(sys.argv[2])
def go(orig):
    m=M(1,2,st,'heap.txt') if orig else M(0,0,st,CODES); m.f(n=int(t0*(60 if orig else 120))); out=[]
    for i in range(60 if orig else 120): m.f(); out.append(m.scr()&0xF8F8F8)
    return out
o=go(1); b=go(0)
df=lambda x,y:(np.abs((x[...,None]>>np.array([16,8,0])&255).astype(int)-(y[...,None]>>np.array([16,8,0])&255)).max(-1)>8).mean()
for nm,q in(('original',o),('codes',b)):
    for s in(0,1):
        d=[df(q[i][s],q[i-1][s])>0.002 for i in range(1,len(q))]; d=[int(x) for x in d]; print(nm,'screen',s,'new',sum(d),'of',len(d),''.join('01'[x] for x in d[:24]))
for s in(0,1):
    r=[]
    for x in b[20:100:1]: r.append(min(df(x[s],y[s]) for y in o))
    r=np.array(r)*100; print('codes screen',s,'nearest original picture differs %%: median %.2f; under 0.3%%: %d of %d'%(np.median(r),(r<.3).sum(),len(r)))
