"""p4.py state "script" [skip]: every polygon of the pictures in between against its place on the way from one real picture to the next (px)."""
import sys, collections; from t import *
st=sys.argv[1]; K=script(sys.argv[2]); skip=int(sys.argv[3]) if len(sys.argv)>3 else 8
m=M(2,4,st,C); buf=np.zeros(8000*5,"<i4"); lim=lambda:int(m.ram[LIM:LIM+4].view("<u4")[0])
fr=[];s=0;prev=lim();first=True;old=[]
g=lambda i:K[min(max(i,0),len(K)-1)]
while s<len(K):
    m.f(*g(s-1 if first else s)); n=L.wm_polys(m.p,buf.ctypes.data,8000); now=buf[:n*5].reshape(-1,5).copy(); l=lim(); first=l!=prev
    if first: s+=1; prev=l
    fr.append((s,first,old,now)); old=now      # polys now = shown in the next frame
# picture shown in frame i is fr[i][2]; a step begins in the frame after `first`
ix=[i+1 for i in range(len(fr)-1) if fr[i][1]]
res={1:[],2:[],3:[]}; un=tot=0; W=[]
def by(a):
    d=collections.defaultdict(list)
    for p in a: d[tuple(int(x) for x in p[:3])].append(p[3:]/256)
    return d
for a,b in zip(ix[skip:],ix[skip+1:]):
    if b-a!=4 or b>=len(fr): continue
    A,B=by(fr[a][2]),by(fr[b][2])
    if fr[a+1][2] is fr[a][2]: continue
    for j in (1,2,3):
        H=by(fr[a+j][2])
        for key,v in H.items():
            tot+=len(v)
            if not(len(A.get(key,[]))==len(v)==len(B.get(key,[]))): un+=len(v); continue
            pa,pb,ph=map(np.array,(A[key],B[key],v))
            f=j/4
            # same order in the lists when nothing was cut: try it first, then the best pair
            e0=np.abs(pa+(pb-pa)*f-ph).max(1)
            for q in np.flatnonzero(e0>.3):
                x=ph[q]; ia=np.argsort(np.abs(pa-x).max(1))[:4]; ib=np.argsort(np.abs(pb-x).max(1))[:4]
                e0[q]=min(e0[q],min(float(np.abs(pa[u]+(pb[w]-pa[u])*f-x).max()) for u in ia for w in ib))
            ok=((np.minimum(ph,pa)>14)&(np.minimum(ph,pb)>14)&(ph<[242,178])&(pa<[242,178])&(pb<[242,178])).all(1); e0=e0[ok]; ph,pa,pb=ph[ok],pa[ok],pb[ok]
            if not len(e0): continue
            res[j]+=list(e0); q=int(e0.argmax()); W.append((round(float(e0[q]),2),fr[a][0],j,hex(key[0]&0xffffffff),ph[q].round().astype(int).tolist(),(pb[q]-pa[q]).round(1).tolist()))
print(sys.argv[1:],"polygons",tot,"no pair %.1f%%"%(100*un/max(1,tot)))
for j in res:
    e=np.array(res[j] or [0]); print("  %d/4: median %.3f p90 %.3f p99 %.2f max %.1f px"%(j,np.median(e),np.percentile(e,90),np.percentile(e,99),e.max()))
W.sort(reverse=True); print("  worst",W[:8]); print("  textures",collections.Counter(w[3] for w in W if w[0]>1).most_common(6))
