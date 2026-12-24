import sys
A=sys.argv[:]; sys.argv=['x',A[1],A[2],A[3]]
from cmp import *
import collections
# mid.py state script steps: each polygon of the picture half way against the middle of its place in both real pictures (pixels)
N=int(A[3]); m=M(2,4,A[1],CODES); step=[0]; buf=np.zeros(6000*5,'<i4')
@C.CFUNCTYPE(None,C.c_uint32,P)
def cb(pc,r): step[0]+=1
exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P)); fr=[]
def polys():
    n=L.wm_polys(m.p,buf.ctypes.data,6000); return buf[:n*5].reshape(-1,5).copy()
for i in range(N*2+8):
    k_,t=inp(step[0]); m.f(k_,t); fr.append((fld(m,'PHASE'),polys(),m.scr(),fld(m,'VALID'),fld(m,'MIX')))
E=[]; miss=tot=0; bad=collections.defaultdict(list); rest=[]; nohalf=0
# a picture is a half-way one when the polygon list differs; sides are told by PHASE at the end of the frame
for ph in (0,1):
    e=[];w=[];un=0;al=0
    for i in range(6,len(fr)-1):
        if fr[i][0]!=ph: continue
        g=[collections.defaultdict(list) for _ in range(3)]
        for j,q in enumerate((fr[i-1][1],fr[i][1],fr[i+1][1])):
            for p in q: g[j][tuple(int(x) for x in p[:3])].append(p[3:]/256)
        for k_,v in g[1].items():
            al+=len(v)
            if not(len(g[0][k_])==len(v)==len(g[2][k_])) : un+=len(v); continue
            if len(v)>4: 
                # many equal ones: order by nearest
                pass
            a=np.array(g[0][k_]);h=np.array(v);b=np.array(g[2][k_])
            for x in h:
                # best pair (a,b) whose middle is nearest, among pairs that moved under 40 px
                ia=np.argsort(np.abs(a-x).max(1))[:4]; ib=np.argsort(np.abs(b-x).max(1))[:4]
                best=min((float(np.abs((a[p]+b[q])/2-x).max()),float(np.abs(a[p]-b[q]).max())) for p in ia for q in ib)
                e.append(best[0]); w.append((best[0],best[1],i,k_[0]&0xffffffff,tuple(x.round(1))))
    e=np.array(e or [0]); print(A[1:],'phase',ph,'polys',al,'no pair %.1f%%'%(100*un/max(al,1)),'px off the middle: median %.2f p99 %.2f max %.1f, over 1 px %.2f%%'%(np.median(e),np.percentile(e,99),e.max(),100*(e>1).mean()))
    w.sort(reverse=True); rest.append(w)
for w in rest:
    c=collections.Counter(hex(x[3]) for x in w if x[0]>1.5); print('  worst',w[:5],'textures',c.most_common(5))
