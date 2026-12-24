import sys; sys.path.insert(0,'games/usm120/notes'); import host_scenes as h, os, glob
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
def go(j):
    st,seed,a,secs,key=j; tail="".join(f",{secs+1+2*i}:1:.2" for i in range(7)); tag=f'lg{st}{seed}{a}'
    k=(h.random_keys(seed,secs)+tail) if key is None else key; S=secs+(16 if key is None else 0)
    t=h.host(tag,S,*(["--state-in",h.state(st)] if st!='boot' else []),'--keys',k,'--watch',h.STEPS+",020A3004,020A3050",'--shot',f"{secs},{secs+8 if key is None else secs*.75},{S-.2}",codes='out/new.txt',arm9=a)
    last=0;prev=None;n=0;gap=0;old=0;m2=0;c=0
    for l in t.splitlines():
        if l.startswith('W '):
            _,x,ad,v=l.split(); x=float(x)
            if ad==h.STEPS:
                if v!=prev: gap=max(gap,x-last); last=x; prev=v; n+=1
            elif ad.endswith('04'): c+=1; m2+=v=='2'
            else: old+=v=='1'
    return f"{st} {seed} x{a}: steps {n}, last at {last:.1f} of {S}, longest stop {gap:.1f}, 120 mode {100*m2/c:.0f}%, other order {100*old/c:.0f}%, {h.stats(t)}"
J=eval(sys.argv[1])
with T(3) as p:
    for r in p.map(go,J): print(r,flush=True)
f=sorted(glob.glob(h.OUT+'/lg*.ppm')); I=Image.new('RGB',(192*len(f),288))
for i,n in enumerate(f): I.paste(Image.open(n).resize((192,288)),(192*i,0)); os.remove(n)
I.save('out/usm/lg.png'); print([os.path.basename(n)[2:-4] for n in f])
