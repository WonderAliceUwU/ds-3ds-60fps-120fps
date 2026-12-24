# path.py course.. : records the leading CPU kart's path (original), then drives the player along it and saves the keys
import sys,os,numpy as np,time
sys.path.insert(0,"games/mkds120/notes")
from scenes import *
S="<temp>"
FAST=S+"myhost/bf/host"; ENV={"NULL3D":"1","LLVM_PROFILE_FILE":"/dev/null"}
def rec(f,sizes):
    dt=np.dtype([("t","<f8"),("hz","<u4"),("lag","<u4")]+[(f"r{i}",f"V{n}") for i,n in enumerate(sizes)]); return np.fromfile(f,dt)
def vec(r): return np.frombuffer(r.tobytes(),"<i4").reshape(len(r),-1)
def go(a):
    c,secs=a.split(":") if ":" in a else (a,"60"); secs=float(secs); mode=os.environ.get("PMODE","2")
    st=state(c if c in MODES else "gp "+c); pf=f"{S}path_{c}.txt"
    if not os.path.exists(pf):
        lf=S+f"path_{c}.log"
        host("original",90,"--state-in",st,"--log",lf,"--ranges",",".join(f"*217ACF8+{i*0x5a8+0x80:x}:c" for i in range(8)),binary=FAST,env=ENV)
        r=rec(lf,[12]*8); os.remove(lf); best=None
        for i in range(1,8):
            p=vec(r[f"r{i}"])[::4]/4096.; d=np.abs(np.diff(p,axis=0)).sum()
            if best is None or d>best[0]: best=(d,p)
        p=best[1]; keep=[p[0]]
        for q in p[1:]:
            if np.hypot(*(q-keep[-1])[[0,2]])>6: keep.append(q)
        open(pf,"w").write("\n".join(f"{q[0]:.2f} {q[2]:.2f}" for q in keep))
    P=np.loadtxt(pf); D=np.hypot(*(P[20:]-P[20]).T); far=np.nonzero(D>150)[0]
    if len(far) and not os.path.exists(pf+".1"):
        k=[i for i in range(far[0]+40,len(D)) if D[i]<25]; open(pf+".1","w").close()
        if k:
            i=k[0]
            while i+1<len(D) and D[i+1]<D[i]: i+=1
            np.savetxt(pf,P[20:20+i],"%.2f")
    kf=f"{S}keys_{c}.txt"; lf=S+f"run_{c}.log"
    host("original",secs,"--state-in",st,"--pilot",pf,"--pilotout",kf,"--pilotmode",mode,"--log",lf,"--ranges","*217ACF8+80:c,*21755FC+0:140,*217ACF8+4c:4",binary=FAST,env=ENV)
    r=rec(lf,[12,0x140,4]); p=vec(r["r0"])/4096.; s=vec(r["r1"])
    dist=np.hypot(*np.diff(p,axis=0)[:,[0,2]].T).sum()
    P=np.loadtxt(pf); nn=[int(np.argmin(((P-q[[0,2]])**2).sum(1))) for q in p[::30]]; u=np.unwrap(np.array(nn)*2*np.pi/len(P))
    print("progress along path pts",nn[8::8],end=" "); print(c,"path pts",sum(1 for _ in open(pf)),"driven",round(dist),"max step",round(float(np.hypot(*np.diff(p,axis=0)[:,[0,2]].T).max()),2),"drift/onfloor bits",round(float(((vec(r['r2'])[:,0]&8)!=0).mean()),2),flush=True)
if __name__=="__main__":
  t=time.time(); each(go,sys.argv[1:]); print(round(time.time()-t),"s")
