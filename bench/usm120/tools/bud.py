import sys; sys.path.insert(0,'out'); from lat import *
import collections
def b(j):
    n,a,codes=j; 
    if n.startswith('rnd'): st,secs,k=n[3:],15,['--keys',h.random_keys(int(a)+3,15)]
    else: st,secs,keys,*_=h.SCENES[n]; k=['--gkeys',keys]
    F={'C':'020A3044','U':'020A3048','T':'020A304C','S':'020A303C','D':'020A3008','M':'020A3004'}
    t=h.subprocess.run([h.HOST,h.ROM,'--secs',str(secs),'--state-in',h.state(st),*k,'--codes',codes,'--watch',','.join(F.values())],env=dict(os.environ,REFRESH='0',ARM9X=a,REP=str(secs)),capture_output=True,text=True).stdout
    w=collections.defaultdict(dict)
    for l in t.splitlines():
        if l.startswith('W '): _,x,ad,v=l.split(); w[x][ad]=int(v)
    seen={}
    for x in w.values():
        if x[F['M']]==2: seen[x[F['D']]]=x
    s=list(seen.values())[5:]; u=np.array([x[F['U']] for x in s]); c=np.array([x[F['C']] for x in s]); T0=np.array([x[F['T']] for x in s])
    return f"{n:12s} x{a} images {h.stats(t)} LATE {np.mean((T0>150)&(T0<200))*100:.0f}% used med {np.median(u):.0f} p95 {np.percentile(u,95):.0f} max {u.max()} | >180: {(u>180).mean()*100:.1f}% >250: {(u>250).mean()*100:.1f}% | cost {np.median(c):.0f} {c.max()} | left at start min {T0.min()} med {np.median(T0):.0f}"
with T(2) as p:
    js=[(n,a,'out/new.txt') for a in sys.argv[1:] for n in ('walk','venom','fight','rndfootball','rndsuburb','rndpark')]
    for r in p.map(b,js): print(r,flush=True)
