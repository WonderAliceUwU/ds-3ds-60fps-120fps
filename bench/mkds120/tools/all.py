# all.py: every texture group of the scene by distance: how far in-between pictures are from half way, first codes against new
from geom import *
def go(j):
    c,codes,a,b=j; name,tag=(c.split("+")+[""])[:2]; tag="_"+tag if tag else ""
    r=geom("al"+c+str(codes)[-6:-4],state(name if name in list(MODES)+["ghost","replay"] else "gp "+name),f"{S}keys_{name}{tag}.txt","120",a,b,codes=codes); Z=[]
    def grp(p):
        k=np.nonzero(np.r_[True,(p["tex"][1:]!=p["tex"][:-1])|(p["pal"][1:]!=p["pal"][:-1])])[0]; e=np.r_[k[1:],len(p)]; d={}
        for i,j in zip(k,e): d.setdefault((int(p["tex"][i]),int(p["pal"][i]),j-i),[]).append((p["x"][i:j].mean(),p["y"][i:j].mean(),p["w"][i:j].mean()))
        return d
    G=[grp(x[2]) for x in r]
    for A,M,B in zip(G,G[1:],G[2:]):
        for k,v in M.items():
            if k[2]<3 or len(v)!=1 or len(A.get(k,[]))!=1 or len(B.get(k,[]))!=1: continue
            a,m,b_=A[k][0],v[0],B[k][0]
            if np.hypot(b_[0]-a[0],b_[1]-a[1])<25: Z.append((m[2],np.hypot(m[0]-(a[0]+b_[0])/2,m[1]-(a[1]+b_[1])/2)))
    Z=np.array(Z); out=[]
    for lo,hi in((0,6),(6,15),(15,40),(40,400)):
        z=Z[(Z[:,0]>=lo)&(Z[:,0]<hi),1]; out.append(f"w {lo}-{hi}: {z.mean():.3f}/{np.percentile(z,95):.2f} ({len(z)})")
    return f"{c:20}{os.path.basename(codes):18} mean/p95 px  "+"  ".join(out)
cs=[S+"v1_published.txt","games/mkds120/codes.txt"]
for x in each(go,[(c,k,8,22) for c in sys.argv[1:] for k in cs],2): print(x)
