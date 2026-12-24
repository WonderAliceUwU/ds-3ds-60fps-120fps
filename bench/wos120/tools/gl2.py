"""gl.py state seconds : OpenGL. The original at 60 (x4) against the codes with the emulator's automatic choices:
how many pictures are new, how unlike the original the real ones are, GL errors"""
import subprocess,os,sys,numpy as np
S=os.path.dirname(os.path.abspath(__file__))+"/"; D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))]); st,sec=sys.argv[1],float(sys.argv[2])
KEYS=sys.argv[3] if len(sys.argv)>3 else "0.5:40:1.0,1.6:1:0.08,2.0:10:0.6"
def run(codes,rf,a9,tag):
    f=f"{S}o/gl_{tag}_{st}.raw"; a=[S+"gl/b/host",S+"repo/roms/Spider-Man - Web of Shadows.nds","--secs",str(sec),"--state-in",f"{S}st/{st}.mln","--keys",KEYS,"--clip",f"0.1:{sec}","--clipout",f,"--shot",str(sec-.3),"--out",f"{S}o/gl_{tag}_{st}"]+(["--codes",codes] if codes else [])
    r=subprocess.run(a,env=dict(os.environ,REFRESH=str(rf),ARM9X=str(a9),TH2D="1"),capture_output=True,text=True); q=np.fromfile(f,D); os.remove(f); p=q["p"]
    er=[l for l in r.stderr.splitlines() if 'GL error' in l or 'abort' in l]; print(tag,st,len(q),'pictures',er[:2],r.stdout.splitlines()[-1][:110]); return q["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
to,o=run(None,1,4,"orig"); tc,c=run(S+"repo/games/wos120/codes.txt",0,0,"c120")
for n,sl in(("upper",slice(0,192)),("lower",slice(192,384))):
    O=o[:,sl,:,1];X=c[:,sl,:,1]; new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); on=sum((O[i]!=O[i-1]).any() for i in range(1,len(O))); R=[];DT=[]
    for i in range(1,len(O)-10):
        if (O[i]==O[i-1]).all(): continue
        js=[j for j in range(len(X)) if abs(tc[j]-to[i])<=.14]; e=[float((np.abs(X[j]-O[i])>12).mean()) for j in js]; b=int(np.argmin(e)); R.append(e[b]); DT.append((tc[js[b]]-to[i])*119.65)
    fl=[(int(((X[i-1]==X[i+1])&(np.abs(X[i]-X[i-1])>24)).sum()),i) for i in range(1,len(X)-1)]; fl.sort(reverse=True); R=np.array(R or [0]); w=int(np.argmax(R))
    print(' ',n,'new: original',on,'120:',new,'of',len(X),'| original pictures not found (>0.5%% unlike) %d of %d, median %.3f%% worst %.2f%% (#%d) | delay median %.0f'%((R>.005).sum(),len(R),100*np.median(R),100*R.max(),w,np.median(DT or [0])),'| worst flash px',fl[:3])
