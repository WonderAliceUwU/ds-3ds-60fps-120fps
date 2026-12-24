# glcmp.py: OpenGL against software, picture by picture. Is each one closest to the same picture, and how far from it?
from routes import *
D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
def clip(b,v,st,k,w,tag):
    f=S+f"gc_{b}_{tag}.raw"; ex=["--keysfile",k[1:]] if k.startswith("@") else []
    host(v,w[1]+.05,"--state-in",st,"--clip",f"{w[0]}:{w[1]}","--clipout",f,*ex,k="" if ex else k,binary=S+b+"/b/host",env={"TH2D":"1"}); a=np.fromfile(f,D); os.remove(f)
    p=a["p"]; return a["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
def go(j):
    n,v,a,b=j; st,k=R[n][:2] if n in R else (state("gp "+n.split("+")[0]),"@"+S+f"keys_{n.replace('+','_')}.txt"); tag=f"{os.getpid()}{n}{v[:3]}{len(v)}{a}".replace("+","")
    t,s=clip("tr",v,st,k,(a,b),tag); t2,g=clip("ogl",v,st,k,(a,b),tag); out=f"{n:12}{v:9}{a:>5}-{b:<5}"
    for i,sc in enumerate((slice(0,192),slice(192,384))):
        X=s[:,sc]; Y=g[:,sc]; d=lambda x,y:np.abs(x-y).max(-1); same=[];big=[];late=[]
        for q in range(1,len(X)-1):
            e=[float(np.abs(Y[q]-X[q+o]).mean()) for o in(-1,0,1)]; same.append(e[1]); big.append(float((d(Y[q],X[q])>40).mean()*100))
            if e[1]>min(e[0],e[2])+.02: late.append((round(float(t[q]),3),[round(z,2) for z in e]))
        out+=f" | {'upper' if not i else 'lower'}: mean diff {np.mean(same):.2f} worst {np.max(same):.2f}; very different pixels {np.mean(big):.2f}% worst {np.max(big):.1f}%; closer to another {len(late)}/{len(same)} {late[:3]}"
    return out
if __name__=="__main__":
    J=[x.split(":") for x in sys.argv[1:]]
    with ThreadPoolExecutor(3) as ex:
        for x in ex.map(go,[(n,v,float(a),float(b)) for n,a,b in J for v in("original","120")]): print(x,flush=True)
