# ev.py STATE SECS KEYS ADDR,ADDR.. : times when each value changes, and steps (dt) in the 3 modes
import sys,subprocess,re,os
S=os.path.dirname(os.path.abspath(__file__)); st,secs,keys,ad=sys.argv[1:5]
W=ad+',02109B90'; ps=[]
for tag,x in(('o1',[]),('o2',['--x','2']),('p',['--r','2','--x','0','--codes'])):
    ps.append((tag,subprocess.Popen([sys.executable,S+'/h.py','ev'+tag+st,secs,'--in',st,'--keys',keys,'--watch',W,'--quiet']+x)))
for tag,p in ps:
    p.wait(); V={}; ev={}; dts=[]
    for l in open(f'{S}/r/ev{tag}{st}.log'):
        if not l.startswith('W '): continue
        _,t,a,v=l.split(); t=float(t); v=int(v)
        if a=='02109B90': dts.append((t,v)); continue
        if a in V and V[a]!=v and V[a]<100000: ev.setdefault(a,[]).append(f'{t:.3f}:{V[a]}>{v}' )
        V[a]=v
    half=[v for t,v in dts if t>1]; from_=sorted(half)
    print(tag,{'o1':'60Hz x1','o2':'60Hz x2','p':'120 patch'}[tag],'dt median',from_[len(half)//2],'mean %.1f'%(sum(half)/len(half)),'max',from_[-1])
    for a in ev: print('   ',a,*ev[a][:14])
