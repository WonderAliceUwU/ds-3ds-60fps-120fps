"""ramcmp.py STATE GKEYS SECS DUMPS(steps) [tag]: whole memory at the same step, original vs 120"""
import sys,os,subprocess,struct
import numpy as np
from concurrent.futures import ThreadPoolExecutor
R="<repo>"; HOST=R+"/out/host/b/host"
def run(st,gk,secs,dumps,tag,v,a=None):
    c=[HOST,R+"/roms/Ultimate Spiderman.nds","--secs",str(secs),"--gkeys",gk,"--gdump",dumps,"--out",f"{R}/out/usm/{tag}{v}","--save",R+"/out/usm/w.sav","--state-in",f"{R}/out/usm/{st}.mln"]
    if v!='o':c+=["--codes",os.environ.get('CODES',R+'/out/c.txt')]
    t=subprocess.run(c,env=dict(os.environ,REFRESH='1' if v=='o' else '0',ARM9X=a or os.environ.get('A'+v,'1' if v=='o' else '4'),REP=str(secs)),capture_output=True,text=True).stdout
    return [l for l in t.splitlines() if l[:1] in 'dt' ]
def cmp(tag,d):
    a,b=(np.fromfile(f'{R}/out/usm/{tag}{v}_g{d}.ram','<u4') for v in 'ox')
    i=np.nonzero(a!=b)[0]; ad=0x2000000+4*i
    ad=ad[(ad<0x20a1a98)|(ad>=0x20a77c0)]          # the caves
    # runs
    out=[];
    for x in ad:
        if out and x-out[-1][1]<=64: out[-1][1]=x; out[-1][2]+=1
        else: out.append([x,x,1])
    return len(ad),out,a,b
if __name__=='__main__':
    st,gk,secs,dumps=sys.argv[1:5]; tag=sys.argv[5] if len(sys.argv)>5 else 'r'
    with ThreadPoolExecutor(2) as p: r=list(p.map(lambda v:run(st,gk,secs,dumps,tag,v),'ox'))
    for x in r: print(x)
    for d in dumps.split(','):
        n,out,a,b=cmp(tag,d); print('step',d,'words that differ',n,'of',a.size); print('  ',[f'{x:07X}-{y:07X}({c})' for x,y,c in out][:40])
        os.remove(f'{R}/out/usm/{tag}o_g{d}.ram');os.remove(f'{R}/out/usm/{tag}x_g{d}.ram')
