"""lat.py CODES|- ARM9 [scene...]: ms from key to first picture (either screen) that differs, 8 phases; and the first whole one"""
import sys,os; sys.path.insert(0,'games/usm120/notes'); os.environ.setdefault('HOST','out/host/b/host')
import host_scenes as h, numpy as np
from concurrent.futures import ThreadPoolExecutor as T
D=np.dtype([("t","<f8"),("k","<u4"),("s","<u4",(2,192,256))])
T0=2.0
SC={ # state, base keys, key pressed
 'jump':('suburb','',':2:.3'),'attack':('football','',':1:.3'),'swing':('suburb','0.5:10:4,1.4:2:.1',':2:.3'),
 'turn':('suburb','0.5:10:%.4f',':20:.5'),'run':('chinatown','',':10:.5'),'touch':('suburb','','@220,160:.2'),'web(Y)':('suburb','',':800:.3')}
def go(j):
    codes,a9,n,i=j; st,base,key=SC[n]; hz=60 if codes=='-' else 120
    p=None if i is None else T0+i*.0021
    b=base
    tag=f"lat{os.getpid()}{n}{i}"; raw=f"{h.OUT}/{tag}.raw"
    if '%' in b: b=b%(1.5+(0 if p is None else p-T0))   # let go of one side as the other is pressed
    if '%' in base and p is None: b=base%3
    k=",".join(x for x in (b,'' if p is None else (f"{p:.4f}{key}" if key[0]==":" else f"{p:.4f}:{0x80000000|int(key[1:].split(chr(44))[0])<<8|int(key.split(chr(44))[1].split(chr(58))[0]):X}:.2")) if x) or "9:1:.1"
    env=dict(os.environ,REFRESH='0' if hz==120 else '1',ARM9X=a9,REP='9')
    cmd=[h.HOST,h.ROM,'--secs','2.2','--state-in',h.state(st),'--keys',k,'--raw',raw,'--raw0','1.95','--raw1','2.2']+([] if codes=='-' else ['--codes',codes])
    h.subprocess.run(cmd,env=env,capture_output=True); x=np.fromfile(raw,D); os.remove(raw); return x,p
if __name__=='__main__':
    codes,a9=sys.argv[1:3]
    for s in {SC[n][0] for n in SC}: h.state(s)
    with T(int(os.environ.get('JOBS','2'))) as pool:
        for n in sys.argv[3:] or SC:
            r=list(pool.map(go,[(codes,a9,n,i) for i in [None]+list(range(8))])); b=r[0][0]; o=[]
            for x,p in r[1:]:
                m=min(len(x),len(b)); d=np.nonzero((x['s'][:m]!=b['s'][:m]).any((1,2,3)))[0]; d=[q for q in d if x['t'][q]>p]
                o.append((x['t'][d[0]]-p)*1e3 if d else np.nan)
            print(f"{codes} x{a9} {n:8s} mean {np.nanmean(o):5.1f}  {np.round(o,1)}",flush=True)
