import sys; sys.path.insert(0,'games/usm120/notes'); import host_scenes as h, os, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
def go(j):
    n,c,a,r=j; st,secs,keys,*_=h.SCENES[n]; tag=f'au{n}{bool(c)}{a}{r}'; w=f'{h.OUT}/{tag}.pcm'; raw=w+'.raw'
    h.subprocess.run([h.HOST,h.ROM,'--secs','4','--state-in',h.state(st),'--gkeys',keys,'--wav',w,'--raw',raw,'--raw0','1','--raw1','2']+(['--codes',c] if c else []),env=dict(os.environ,REFRESH=r,ARM9X=a,REP='4'),capture_output=True)
    x=np.fromfile(w,'<i2').astype(float); p=np.fromfile(raw,np.uint8).reshape(-1,12+2*4*256*192)[:,12:]; os.remove(w); os.remove(raw); return x,p
with T(3) as p:
    for n in ('swing','fight','venom'):
        o,x,q=p.map(go,[(n,None,'2','1'),(n,'out/new.txt','4','0'),(n,'out/new.txt','2','1')])
        rms=lambda a:[int(np.sqrt((a[i:i+32768*2]**2).mean())) for i in range(0,len(a)-32768*2,32768*2)]
        m=min(len(o[1]),len(q[1])); print(n,'samples',len(o[0]),len(x[0]),'rms per s',rms(o[0]),rms(x[0]),'| zero runs',int((np.convolve((x[0][::2]==0),np.ones(300),'valid')==300).sum()),int((np.convolve((o[0][::2]==0),np.ones(300),'valid')==300).sum()),'| no register: same pictures',int((o[1][:m]==q[1][:m]).all(1).sum()),'of',m,flush=True)
