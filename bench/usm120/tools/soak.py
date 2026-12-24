"""soak.py SECS JOB...  JOB = state:seed:arm9 ; random keys, looks for a stop of the step counter"""
import sys;sys.path.insert(0,'out')
import ramcmp as r,subprocess,os,random,time
from concurrent.futures import ThreadPoolExecutor as T
C=os.environ.get('CODES',r.R+'/out/c.txt')
def keys(seed,secs):
    R=random.Random(seed);k=[];t=.3
    while t<secs:                                   # directions: mostly right
        d=R.choice(["10"]*5+["20","40","80","50","60"]);l=R.uniform(.3,3);k.append(f"{t:.2f}:{d}:{l:.2f}");t+=l
    t=.5
    while t<secs:
        b=R.choice(["2"]*4+["1"]*4+["800","200","100","400"]);l=R.choice([.08,.1,.2,.8]);k.append(f"{t:.2f}:{b}:{l:.2f}");t+=l+R.uniform(.05,.6)
    return ",".join(k)
def go(j):
    st,seed,a=j.split(':');secs=sys.argv[1];t0=time.time();v='o' if a[0]=='o' else 'x';a=a.lstrip('o')
    c=[r.HOST,r.R+"/roms/Ultimate Spiderman.nds","--secs",secs,"--keys",keys(int(seed),float(secs)),"--out",r.R+f"/out/usm/soak{st}{seed}{a}{v}","--save",r.R+"/out/usm/w.sav","--state-in",f"{r.R}/out/usm/{st}.mln","--watch","213CF4C","--shot",",".join(f"{float(secs)*(i+1)/8-.1:.1f}" for i in range(8))]
    if v=='x':c+=["--codes",C]
    t=subprocess.run(c,env=dict(os.environ,REFRESH='0' if v=='x' else '1',ARM9X=a,REP=secs),capture_output=True,text=True).stdout
    last=0;gap=(0,0);n=0;p=None
    for l in t.splitlines():
        if l.startswith('W '):
            q=l.split();T_=float(q[1])
            if q[3]!=p:
                if T_-last>gap[0]:gap=(round(T_-last,2),round(last,2))
                last=T_;p=q[3];n+=1
    return j,'steps',n,'longest stop',gap,'last step at',round(last,2),[l[2:] for l in t.splitlines() if l.startswith('t ')],round(time.time()-t0,1)
with T(4) as p:
    for q in p.map(go,sys.argv[2:]): print(*q)
