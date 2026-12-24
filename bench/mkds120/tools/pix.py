# pix.py course..: the pictures of short clips along a race, original against 120
import sys,os,numpy as np; sys.path.insert(0,"games/mkds120/notes")
from scenes import *
S="<temp>"
D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
def clip(c,v,w):
    f=S+f"px_{c}_{v}.raw"
    host(v,w[-1][1]+.05,"--state-in",state(c if c in list(MODES)+["ghost","replay"] else "gp "+c),"--keysfile",S+f"keys_{c}.txt","--clip",",".join(f"{a:.4f}:{b:.4f}" for a,b in w),"--clipout",f)
    r=np.fromfile(f,D); os.remove(f); p=r["p"]; return r["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
def go(c):
    w=[(x,x+.1) for x in np.arange(5,41,3.6)]
    t0,a=clip(c,"original",w); t1,b=clip(c,"120",w)
    eq=n=0; lag=[]; T=S=0; res=[]
    for i,t in enumerate(t0):
        j=int(np.argmin(abs(t1-t)))
        if abs(t1[j]-t)>.0045: continue
        # the original's picture shown at t: where in the 120 version is the same picture?
        k=[d for d in(-2,-1,0,1,2) if 0<=j+d<len(b) and (b[j+d][:192]==a[i][:192]).all()]; lag+=k[:1] if k else ["no"]
        k2=[d for d in(-2,-1,0,1,2) if 0<=j+d<len(b) and (b[j+d][192:]==a[i][192:]).all()]; res+=k2[:1] if k2 else ["no"]
    from collections import Counter
    return c,Counter(lag),Counter(res),t0,a,t1,b
if __name__=="__main__":
    for c,*r in each(lambda c: go(c)[:3],sys.argv[1:],3): print(c,"top",dict(r[0]),"bottom",dict(r[1]))
