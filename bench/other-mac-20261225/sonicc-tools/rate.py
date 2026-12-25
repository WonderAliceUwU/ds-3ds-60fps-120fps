# rate.py STATE SECS T0 KEYS : game ms per real second (total 0x02109B94) and steps/s (count 0x02109B64) in 3 modes
import sys,subprocess,os
S=os.path.dirname(os.path.abspath(__file__)); st,secs,t0,keys=sys.argv[1:5]; t0=float(t0); ps=[]
for tag,x in(('o1',[]),('o2',['--x','2']),('p',['--r','2','--x','0','--codes'])):
    ps.append((tag,subprocess.Popen([sys.executable,S+'/h.py','rt'+tag+st,secs,'--in',st,'--keys',keys,'--watch','02109B94,02109B64','--rep',secs]+x,stdout=subprocess.PIPE,text=True)))
for tag,p in ps:
    out=p.communicate()[0]; V={}
    for l in open(f'{S}/r/rt{tag}{st}.log'):
        if l.startswith('W '):
            _,t,a,v=l.split(); t=float(t)
            if t>=t0: V.setdefault(a,[]).append((t,int(v)))
    r=[]
    for a in('02109B94','02109B64'):
        x,y=V[a][0],V[a][-1]; r.append((y[1]-x[1])/(y[0]-x[0]))
    ch=[l for l in out.splitlines() if l.startswith('t ')]
    print(f'{st:8} {tag:3} game time {r[0]/10:.1f} % of real, {r[1]:.1f} steps/s |',ch[-1].split('that ')[1] if ch else '')
