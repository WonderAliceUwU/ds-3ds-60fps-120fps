from pg import *
from PIL import Image
c,tag,a,b=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4])
def clip(v,codes):
    f=f"{S}vw_{v}_{os.path.basename(codes or 'x')}.raw"; host(v,b+.05,"--state-in",state(name_(c)),"--keysfile",f"{S}keys_{c}{tag}.txt","--clip",f"{a}:{b}","--clipout",f,binary=S+"geo/b/host",codes=codes)
    R=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))]); x=np.fromfile(f,R); os.remove(f); return x
im=lambda p,Z=3:Image.fromarray(np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.uint8)[95:192,40:216]).resize((176*Z,97*Z),0)
V=[clip("original",None),clip("120",S+"v2_published.txt"),clip("120",CODES)]
n=int(sys.argv[5]); Z=3; W=Image.new("RGB",(176*Z*n,97*Z*3))
t0=V[1]["t"][0]
for r,x in enumerate(V):
    for i in range(n):
        k=np.abs(x["t"]-(a+.0002+i/119.65)).argmin() if r else np.abs(x["t"]-(a+.0002+(i//2*2+int(sys.argv[7]))/119.65)).argmin(); W.paste(im(x["p"][k],Z),(176*Z*i,97*Z*r))
W.save(sys.argv[6])
