# OpenGL, 4x: spark-colored pixels round the kart in every picture: do half-way pictures have them as the real ones do?
from routes import *; import re
sc=2
def go(j):
    n,a,b,v=j; st,k=R[n][:2]; f=S+f"gs{n}{v[:3]}{len(v)}{a}.raw"
    host(v,b+.05,"--state-in",st,"--full",f"{a}:{b}","--fullout",f,"--keysfile",k[1:],binary=HOST,env={"GLSCALE":str(sc)}); q=np.fromfile(f,"u1").reshape(-1,386*sc,256*sc,4)[:,90*sc:190*sc,70*sc:190*sc,2::-1].astype(int); os.remove(f)
    r,g,b_=q[...,0],q[...,1],q[...,2]; return ((r>235)&(g>110)&(b_<90)).sum((1,2)),((b_>235)&(g>120)&(r<130)).sum((1,2)),q
J=[("gdrift",a,a+5.,v) for a in(5.,10.,15.) for v in("original","120")]
with ThreadPoolExecutor(3) as ex:
    for j,(o,b,q) in zip(J,ex.map(go,J)):
        s="" 
        if j[3]=="120":
            t=np.abs(q[2:]-q[:-2]).max(-1); 
            lo=np.minimum(q[2:],q[:-2]); hi=np.maximum(q[2:],q[:-2]); out=((q[1:-1]<lo-60)|(q[1:-1]>hi+60)).any(-1).mean((1,2))*100; s=f" pixels unlike both neighbours: even {out[::2].mean():.2f}% odd {out[1::2].mean():.2f}% worst {out.max():.1f}%"
        print(j[1],j[3],"orange px: mean by parity",o[::2].mean().round(1),o[1::2].mean().round(1),"pictures with sparks",int((o>20*sc).sum()),"of",len(o),"| blue",b[::2].mean().round(1),b[1::2].mean().round(1),int((b>20*sc).sum()),s,flush=True)
