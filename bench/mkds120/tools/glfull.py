# full size OpenGL pictures (GLSCALE) of consecutive refreshes
import sys; from routes import *; from PIL import Image
n,t0,cnt,crop,out=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),[int(x) for x in sys.argv[4].split(",")],sys.argv[5]
sc=int(os.environ.get("GLSCALE","4")); st,k=R[n][:2]; ex=["--keysfile",k[1:]] if k.startswith("@") else []; W=[]
for v in os.environ.get("VS","original|120").split("|"):
    f=S+f"gf{os.getpid()}.raw"; host(v,t0+.3,"--state-in",st,"--full",f"{t0}:{t0+.2}","--fullout",f,*ex,k="" if ex else k,binary=S+"ogl/b/host",env={"GLSCALE":str(sc)}); a=np.fromfile(f,"u1").reshape(-1,386*sc,256*sc,4)[:,:,:,2::-1]; os.remove(f)
    x0,y0,x1,y1=[c*sc for c in crop]; m=[a[i,y0:y1,x0:x1] for i in range(cnt if v!="original" else cnt//2)]
    if v=="original": m=[z for z in m for _ in(0,1)]
    W.append(np.hstack(m))
im=Image.fromarray(np.vstack(W)); im.thumbnail((2000,2000)); im.save(out); print(im.size)
