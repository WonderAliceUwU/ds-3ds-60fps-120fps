from geom import *; from path import rec,vec
def go(a):
    c,secs=a.split(":"); name,tag=(c.split("+")+[""])[:2]; tag="_"+tag if tag else ""; lf=f"{S}cuts_{c}.log"
    host("original",float(secs),"--state-in",state(name if name in list(MODES)+["ghost","replay"] else "gp "+name),"--keysfile",f"{S}keys_{name}{tag}.txt","--log",lf,"--ranges","*217AA34+4:4,*217AA4C+0:c0,217AA4C:4,*217AA4C+24c:4",binary=GH,env=ENV)
    r=rec(lf,[4,0xc0,4,4]); os.remove(lf); C=vec(r["r1"]).astype(float)/4096; st=vec(r["r0"])[:,0]; p=vec(r["r2"])[:,0]
    R=C[:,12:21]; m=abs(np.diff(R,axis=0)).max(1); d=abs(np.diff(C[:,9:12],axis=0)).max(1); f=abs(np.diff(C[:,28:32],axis=0)).max(1); same=np.diff(p)==0
    b=np.nonzero(same&((m>.06)|(d>8)))[0]
    q=lambda x:np.percentile(x[same],[99,99.9]).round(3)
    return f"{a}: rot p99,99.9 {q(m)} move {q(d)}; big steps (step, rot, move) "+" ".join(f"{st[i+1]}:{m[i]:.2f}/{d[i]:.0f}" for i in b[:22])+f" [{len(b)}]"
for x in each(go,sys.argv[1:],4): print(x)
