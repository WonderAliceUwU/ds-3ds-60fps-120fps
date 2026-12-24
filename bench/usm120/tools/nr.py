import sys;sys.path.insert(0,'games/usm120/notes')
import host_scenes as h,os,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
real=h.subprocess.run
def go(j):
    n,codes,refresh,a=j; st,secs,keys,*_=h.SCENES[n]; tag=f'nr{n}{bool(codes)}{refresh}{a}'; raw=h.OUT+'/'+tag+'.raw'
    cmd=[h.HOST,h.ROM,'--secs',str(secs),'--out',h.OUT+'/'+tag,'--state-in',h.state(st),'--gkeys',keys,'--raw',raw,'--raw0','1','--raw1','2.5']+(['--codes',h.CODES] if codes else [])
    t=real(cmd,env=dict(os.environ,REFRESH=refresh,ARM9X=a,REP=str(secs)),capture_output=True,text=True).stdout
    p=np.fromfile(raw,np.uint8).reshape(-1,12+2*4*256*192)[:,12:]; os.remove(raw); return h.stats(t),p
with T(4) as p:
    for n in ('swing','venom'):
        r=list(p.map(go,[(n,0,'1','1'),(n,1,'1','1'),(n,1,'0','1'),(n,1,'0','2')]))
        a,b=r[0][1],r[1][1]; m=min(len(a),len(b)); print(n,'no register: identical pictures',int((a[:m]==b[:m]).all(1).sum()),'of',m,'| 120 at x1',r[2][0],'x2',r[3][0]); print([(i,int((a[i].reshape(-1,4)!=b[i].reshape(-1,4)).any(1).sum())) for i in range(m) if (a[i]!=b[i]).any()])
