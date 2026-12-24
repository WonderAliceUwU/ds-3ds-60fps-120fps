"""gl.py state seconds : OpenGL. The original at 60 (x4) against the codes with the emulator's automatic choices:
how many pictures are new, how unlike the original the real ones are, GL errors"""
import subprocess,os,sys,numpy as np
S=os.path.dirname(os.path.abspath(__file__))+"/"; D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))]); st,sec=sys.argv[1],float(sys.argv[2])
KEYS=sys.argv[3] if len(sys.argv)>3 else "0.5:40:1.0,1.6:1:0.08,2.0:10:0.6"
def run(codes,rf,a9,tag):
    f=f"{S}o/gl_{tag}_{st}.raw"; a=[S+"gl/b/host",S+"repo/roms/Code Lyoko.nds","--secs",str(sec),"--state-in",f"{S}st/{st}.mln","--keys",KEYS,"--clip",f"0.1:{sec}","--clipout",f,"--shot",str(sec-.3),"--out",f"{S}o/gl_{tag}_{st}"]+(["--codes",codes] if codes else [])
    r=subprocess.run(a,env=dict(os.environ,REFRESH=str(rf),ARM9X=str(a9),TH2D="1"),capture_output=True,text=True); q=np.fromfile(f,D); os.remove(f); p=q["p"]
    er=[l for l in r.stderr.splitlines() if 'GL error' in l or 'abort' in l]; print(tag,st,len(q),'pictures',er[:2],r.stdout.splitlines()[-1][:110]); return q["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
to,o=run(None,1,4,"orig"); tc,c=run(S+"repo/games/lyoko120/codes.txt",0,0,"c120")
for n,sl in(("upper",slice(0,192)),("lower",slice(192,384))):
    O=o[:,sl,:,1];X=c[:,sl,:,1]; new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); best=[]
    for i in range(len(X)):
        j=int(np.argmin(np.abs(to-tc[i]))); best.append(min(float((np.abs(O[q]-X[i])>12).mean()) for q in range(max(0,j-5),min(len(O),j+6))))
    b=np.array(best); ev,od=b[::2],b[1::2]; r,h=(ev,od) if np.median(ev)<=np.median(od) else (od,ev)
    print(' ',n,'new %d of %d'%(new,len(X)),'| real: unlike the original median %.3f%% p95 %.2f%%'%(100*np.median(r),100*np.percentile(r,95)),'| half median %.2f%% p95 %.2f%%'%(100*np.median(h),100*np.percentile(h,95)))
