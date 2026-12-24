"""cmp.py STATE KEYS SECS T0 T1 [tag] : exact positions and images, original vs 120"""
import sys,os,subprocess
import numpy as np
from concurrent.futures import ThreadPoolExecutor
R="<repo>"
HOST=os.environ.get('H',R+"/out/host/b/host")
st,keys,secs,t0,t1=sys.argv[1:6]; tag=sys.argv[6] if len(sys.argv)>6 else 'c'
codes=os.environ.get('CODES',R+'/out/c.txt')
W="2293344,2293390,2293394,2145C24,21DB0EC,20A3004".split(',')
W=os.environ.get('W',','.join(W)).split(',')
def run(v):
    d=f'{R}/out/usm/{tag}{v}.raw'
    c=[HOST,R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--gkeys",keys,"--save",R+"/out/usm/w.sav","--state-in",f"{R}/out/usm/{st}.mln","--watch",','.join(W),"--raw",d,"--raw0",t0,"--raw1",t1]
    if v!='o':c+=["--codes",codes]
    env=dict(os.environ,REFRESH='1' if v=='o' else '0',ARM9X=os.environ.get('Ao','1') if v=='o' else os.environ.get('A','4'),REP=secs)
    t=subprocess.run(c,env=env,capture_output=True,text=True).stdout
    w={}
    for l in t.splitlines():
        p=l.split()
        if p[:1]==['W']: w.setdefault(p[2],[]).append((float(p[1]),int(p[3])))
    print(v,[l for l in t.splitlines() if l.startswith('t ')])
    a=np.fromfile(d,dtype=np.dtype([('t','<f8'),('k','<u4'),('a','<u4',(192,256)),('b','<u4',(192,256))])); os.remove(d)
    return w,a
if __name__=='__main__':
    with ThreadPoolExecutor(2) as p: (wo,o),(wx,x)=p.map(run,'ox')
    def seq(w,a):    # values at each change of the step counter
        g=[v for _,v in w['021DB0EC']]; r=[v for _,v in w[a]]; out={}
        for G,v in zip(g,r): out[G]=v          # last sample with that count
        return out
    for a in []:
        so,sx=seq(wo,a),seq(wx,a); ks=sorted(set(so)&set(sx))[1:-1]
        bad=[k for k in ks if so[k]!=sx[k]]
        print(a,'steps',len(ks),'range',max(so.values())-min(so.values()),'different',len(bad),'first',bad[:1] and bad[0]-ks[0],'max diff',max([abs(so[k]-sx[k]) for k in ks] or [0]))
    for scr in 'ab':
        H={}
        for i,f in enumerate(o[scr]): H.setdefault(f.tobytes(),i)
        m=[H.get(f.tobytes(),-1) for f in x[scr]]
        even,odd=m[::2],m[1::2]
        print('screen',scr,'orig images',len(H),'of',len(o),'; 120: exact originals among even',sum(q>=0 for q in even),'/',len(even),'odd',sum(q>=0 for q in odd),'/',len(odd),'distinct',len({f.tobytes() for f in x[scr]}),'of',len(x))
        print('   ',m[:40])
    np.savez(f'{R}/out/usm/{tag}.npz',o=o['a'],x=x['a'],ob=o['b'],xb=x['b'])
