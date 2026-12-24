"""rect.py STATE KEYS SECS [codes]: the loading rectangle at each step, original vs 120 (last value seen with that step count)"""
import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os
st,K,secs=sys.argv[1:4]; C=sys.argv[4] if len(sys.argv)>4 else r.R+'/out/c.txt'
G='0213CF4C'; B=0x2246d7c;W=[f'{B+4*i:X}' for i in range(4)]+['2148150']
def go(v):
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--gkeys",K,"--out",r.R+"/out/usm/rr"+v,"--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/{st}.mln","--watch",','.join(W+[G])]
    if v=='x':c+=["--codes",C]
    t=subprocess.run(c,env=dict(os.environ,REFRESH='1' if v=='o' else '0',ARM9X='1' if v=='o' else '2',REP=secs),capture_output=True,text=True).stdout
    d={};out={};g0=None
    for l in t.splitlines():
        if l.startswith('W '):
            p=l.split();d[p[2]]=int(p[3])
            if len(d)==len(W)+1:
                if g0 is None:g0=d[G]
                out[d[G]-g0]=tuple(d['0'+q] for q in W)
    return out
from concurrent.futures import ThreadPoolExecutor as T
with T(2) as p:o,x=p.map(go,'ox')
f=lambda d,k:d.get(k,())[:4]
ks=sorted(set(o)&set(x)); bad=[k for k in ks if f(x,k) not in (f(o,k-1),f(o,k),f(o,k+1))]
print('steps',len(ks),'different',len(bad)); 
for k in bad[:12]: print(k,o[k],x[k])
