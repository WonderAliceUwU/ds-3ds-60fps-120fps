import sys; codes=sys.argv[1]; J=sys.argv[2:]; sys.argv=['x']; exec(open('out/pix.py').read().split("rows=[]")[0]); import random
im=lambda p:np.stack([p>>16&255,p>>8&255,p&255],-1).astype('u1')
def rk(seed,n):
    r=random.Random(seed); k=[]; t=10
    while t<n: d,m=r.choice(["10"]*5+["20","40","80","50","60"]),r.randint(20,150); k.append(f"{t}:{d}:{m}"); t+=m
    t=30
    while t<n: m=r.choice([5,6,12,40]); k.append(f"{t}:{r.choice(['2']*4+['1']*4+['800','200','100','400'])}:{m}"); t+=m+r.randint(4,36)
    return ",".join(k)
def go1(j):
    st,seed=j.split(':'); r=[]; T0,T1=(3,7)
    for tag,c,a in (('o',None,'2'),('n',codes,'4')):
        raw=f'{h.OUT}/gb{tag}{os.getpid()}{st}{seed}.raw'
        h.host('gb'+tag+st+seed,T1+.1,'--state-in',h.state(st),'--gkeys',rk(int(seed),500),'--raw',raw,'--raw0',str(T0),'--raw1',str(T1),codes=c,arm9=a); x=np.fromfile(raw,D); os.remove(raw); r.append(x['s'].reshape(-1,384,256))
    o,x=r; res=[]; j=0
    d0=[int((x[0]!=g).sum()) for g in o[:12]]; j=int(np.argmin(d0))
    for i in range(0,len(x)):
        lo=max(0,i//2+j-3); near=o[lo:i//2+j+5]
        if len(near)<5: break
        e=np.ones((384,256),bool)
        for g in near: e&=(x[i]!=g)
        res.append((int(e.sum()),i))
    v=[q for q,_ in res]; par=min((0,1),key=lambda p:sum(v[p::2])); w=v[par::2]; s=sorted(res[par::2])[::-1][:3]
    I=[np.hstack([im(o[min(len(o)-1,i//2+j)]),im(x[i])]) for _,i in s[:2]]
    Image.fromarray(np.hstack(I)).save(f'out/usm/gb_{st}{seed}.png')
    return f"{j} {st}:{seed} whole pictures {len(w)}: unexplained px med {np.median(w):.0f} p95 {np.percentile(w,95):.0f} max {max(w)}; >400: {sum(q>400 for q in w)}; top {s}"
with T(int(os.environ.get('JOBS','2'))) as p:
    for r in p.map(go1,J): print(r,flush=True)
