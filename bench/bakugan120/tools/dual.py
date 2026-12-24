from wm import *
import sys
# both screens at the same step: original against codes (second picture of each step)
st,n=sys.argv[1],int(sys.argv[2]); L_=[]
def run(cod):
    m=M(2,4,st,CODES) if cod else M(1,2,st,'heap.txt'); step=[0]; got={}
    @C.CFUNCTYPE(None,C.c_uint32,P)
    def cb(pc,r): step[0]+=1
    exec_off(); exec_on(0x2020ab4); L.wm_cb(C.cast(cb,P))
    while step[0]<n: m.f(); got.setdefault(step[0],[]).append(m.scr())
    L.wm_cb(None); return got
a=run(0); b=run(1); bad=0; ims=[]
for s in range(4,n-1):
    x=a[s][-1]; d=[min((np.abs((x[j]>>8&255).astype(int)-(y[j]>>8&255))>8).mean() for y in b[s]) for j in(0,1)]
    if s%(n//6)==0: ims+=[x]+b[s][:2]; print(s,len(b[s]),[round(q,3) for q in d])
    bad+=max(d)>.02
print('steps that differ',bad,'of',n-5); sheet(ims,'o/dual.png',9)
import collections
print('pictures per step',collections.Counter(len(v) for v in b.values()),'orig',collections.Counter(len(v) for v in a.values()))
flat=[(s,f) for s in sorted(b) for f in b[s]]
idx={s:i for i,(s,_) in reversed(list(enumerate(flat)))}
for s in [s for s in range(4,n-1) if len(b[s])!=2][:8]:
    x=a[s][-1]; i=idx[s]
    print(s,len(b[s]),'match at',[ (j,[round(float((np.abs((x[k]>>8&255).astype(int)-(flat[i+j][1][k]>>8&255))>8).mean()),3) for k in(0,1)]) for j in range(-1,4)], 'orig frames',len(a[s]))
