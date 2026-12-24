from wm import *
m=M(1,4); m.load("title"); rows=[]
def cb(pc,r):
    if pc==0x0204a664: rows.append([m.r(r[0]+4*i) for i in range(40)]+[m.r(m.r(m.r(0x0)*0) ) if 0 else 0])
    else: rows.append(('trk',r[1]&0xffffffff,m.r(r[0]+0x10),m.r(r[0]+0xc)))
f=C.CFUNCTYPE(None,U,C.POINTER(U))(cb); exec_on(0x0204A664,0x02015c78); L.wm_cb(f); m.f(n=1500)
cams=[x for x in rows if x[0]!='trk']; tr=[x for x in rows if x[0]=='trk']
print(len(cams),len(tr),[(hex(a[1]),hex(a[2]),a[3]) for a in tr[:4]], [r if r[0]=='trk' else 'draw' for r in rows[:6]])
a=np.array([c[:40] for c in cams],dtype=np.uint32).astype(np.int32).astype(np.int64)
d=np.abs(np.diff(a,axis=0)); print("vary",[(i,int(d[:,i].max())) for i in range(40) if d[:,i].any()])
mx=d.max(1); print("hist",np.percentile(mx,[50,90,99,99.5,100])); big=np.argsort(-mx)[:12]; print([(int(i),int(mx[i])) for i in big])
