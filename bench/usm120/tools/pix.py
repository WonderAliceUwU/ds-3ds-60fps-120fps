import sys; sys.path.insert(0,'out'); from lat import *
from PIL import Image
rows=[]
def two(N):
    st,secs,keys,t0,t1,scr,_=h.SCENES[N]; r=[]
    for tag,c,a in (('po',None,'1'),('pn','out/new.txt','4')):
        raw=f'{h.OUT}/{tag}{N}.raw'
        h.host(tag+N,secs,'--state-in',h.state(st),'--gkeys',keys,'--raw',raw,'--raw0',str(t0),'--raw1',str(t1),codes=c,arm9=a); x=np.fromfile(raw,D); os.remove(raw); r.append(x['s'][:,scr])
    return r
for N in ('walk','venom','fight'):
    o,x=two(N); c=lambda f,g:int((f!=g).sum())
    v=[]
    for i,f in enumerate(x):
        d=[c(f,g) for g in o]; j=int(np.argmin(d)); v.append((d[j],i,j))
    par=min((0,1),key=lambda p:sum(q[0] for q in v[p::2])); w=sorted(v[par::2][3:-3])[::-1]
    print(N,[q[0] for q in v[par::2]])
    for n,i,j in (w[0],w[len(w)//2]):
        im=lambda p:np.stack([p>>16&255,p>>8&255,p&255],-1).astype('u1')
        df=np.repeat(((x[i]!=o[j])*255).astype('u1')[...,None],3,2)
        rows.append(np.hstack([im(o[j]),im(x[i]),df]))
Image.fromarray(np.vstack(rows[:6])).save('out/usm/px.png')
