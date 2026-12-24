"""cnt.py state secs "taps": words (16 bit) that move by exactly 1 in every step for 5 steps or more = step counters; then who writes them"""
import sys,collections; from play import *
a=sys.argv; ev=eval(a[3]) if len(a)>3 else []
def scan(watch=None):
    m=M(1,4,a[1],'n2.txt' if __import__('os').environ.get('NN') else 'vx.txt'); p=m.ram.view('<i2').copy(); up=np.zeros(p.shape,'i1'); dn=up.copy(); best={}; W=collections.defaultdict(collections.Counter)
    exec_on(0x20d96fc)
    if watch: 
        for w in watch[:15]: mem_on(w,w+2)
    L.wm_evclr()
    def cb(m,t):
        nonlocal p,up,dn
        e=m.events(); 
        if watch:
            for x in e:
                if x['addr']: W[int(x['addr'])&~1][hex(x['pc'])]+=1
        n=int((e['addr']==0).sum()) 
        if n==0: return
        q=m.ram.view('<i2').copy(); d=(q-p).astype('i2'); p=q
        up=np.where(d==1,np.minimum(up+1,100),0).astype('i1'); dn=np.where(d==-1,np.minimum(dn+1,100),0).astype('i1')
        for i in np.nonzero((up>=5)|(dn>=5))[0]: best[int(i)]=max(best.get(int(i),0),int(max(up[i],dn[i])))
    run(m,ev,float(a[2]),cb); mem_off(); exec_off(); return best,W
b,_=scan(); K=[0x2000000+2*i for i in b if 0x2000000+2*i not in(0x23ffc3c,0x2109b64)]
if len(K)>60: print(a[1],'many',len(K)); K=sorted(K,key=lambda x:-b[(x-0x2000000)//2])
_,W=scan(K)
s=collections.defaultdict(list)
for k in K[:15]: s[W[k].most_common(1)[0][0] if W[k] else '?'].append((hex(k),b[(k-0x2000000)//2]))
for w,v in s.items(): print(a[1],w,len(v),v[:4])
