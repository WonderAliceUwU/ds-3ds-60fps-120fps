import subprocess,os,sys,numpy as np
from PIL import Image
S=os.path.dirname(os.path.abspath(__file__))+"/"; D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
R=S+"../../../"; st,sec,keys=sys.argv[1],float(sys.argv[2]),sys.argv[3]; sc=sys.argv[4] if len(sys.argv)>4 else "1"
def run(codes,rf,a9,tag):
    f=f"{S}o/gl_{tag}_{st}.raw"; e=dict(os.environ,REFRESH=str(rf),ARM9X=str(a9),TH2D="1")
    c=[S+"gl/host",R+"roms/Ben 10 Protector of Earth.nds","--secs",str(sec),"--state-in",f"{S}st/{st}.mln","--keys",keys,"--clip",f"0.1:{sec}","--clipout",f,"--shot",str(sec-.3),"--out",f"{S}o/gl_{tag}_{st}"]
    if codes: c+=["--codes",codes]
    r=subprocess.run(c,env=e,capture_output=True,text=True)
    a=np.fromfile(f,D); os.remove(f); p=a["p"]; er=[l for l in r.stderr.splitlines() if 'error' in l.lower() or 'abort' in l]; print(st,tag,len(a),"pictures",er[:2],r.stdout.splitlines()[-1:]); return a["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
to,o=run(None,1,1,"orig"); tc,c=run(R+"games/ben10120/codes.txt",0,0,"c120")
Image.fromarray(np.concatenate([o[len(o)//2],c[len(c)//2],c[len(c)//2+1]],1).astype("u1")).save(f"{S}o/gl_{st}.png")
for n,sl in(("upper",slice(0,192)),("lower",slice(192,384))):
    O=o[:,sl,:,1];X=c[:,sl,:,1]; new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); no=sum((O[i]!=O[i-1]).any() for i in range(1,len(O))); best=[]
    for i in range(len(X)):
        j=int(np.argmin(np.abs(to-tc[i]))); best.append(min(float((np.abs(O[q]-X[i])>12).mean()) for q in range(max(0,j-6),min(len(O),j+7))))
    b=np.array(best); ev,od=b[::2],b[1::2]; r,h=(ev,od) if np.median(ev)<=np.median(od) else (od,ev)
    print(' ',n,'changed %d of %d (original %d of %d)'%(new,len(X),no,len(O)),'| real pictures unlike the original median %.3f%% p95 %.2f%%'%(100*np.median(r),100*np.percentile(r,95)),'| half-way median %.2f%% p95 %.2f%%'%(100*np.median(h),100*np.percentile(h,95)))
