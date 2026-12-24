import subprocess,os,sys,numpy as np
S=os.path.dirname(os.path.abspath(__file__))+"/"; D=np.dtype([("t","<f8"),("s","<f8"),("p","<u4",(384,256))])
# gl.py state seconds: with OpenGL, the original at 60 against the codes: is every second picture one of the original's?
st,sec=sys.argv[1],float(sys.argv[2]); sc=os.environ.get("GLSCALE","1")
def run(codes,rf,a9,tag):
    keys=os.environ.get('KEYS','0.5:10:1.2,1.9:40:0.8,2.8:1:0.1,3.1:20:1.0,4.2:80:0.7'); f=f"{S}o/gl_{tag}_{st}.raw"
    e=dict(os.environ,REFRESH=str(rf),ARM9X=str(a9),TH2D="1")
    r=subprocess.run([S+"gl/b/host",S+"repo/roms/Sonic Chronicles - The Dark Brotherhood.nds","--secs",str(sec),"--state-in",f"{S}st/{st}.mln",*(["--codes",codes] if "none" not in codes else []),"--keys",keys,"--clip",f"0.1:{sec}","--clipout",f,"--shot",str(sec-.3),"--out",f"{S}o/gl_{tag}"],env=e,capture_output=True,text=True)
    a=np.fromfile(f,D); os.remove(f); p=a["p"]; er=[l for l in r.stderr.splitlines() if 'GL error' in l or 'abort' in l]; print(tag,len(a),'pictures',er[:2],(r.stdout.splitlines() or [r.stderr[-200:]])[-1][:200]); return a["t"],np.stack([p>>16&255,p>>8&255,p&255],-1).astype(np.int16)
to,o=run(S+"none.txt",1,1,"orig"); tc,c=run(S+os.environ.get("CODES","n4.txt"),0,4,"c120")
for n,sl in(("upper",slice(0,192)),("lower",slice(192,384))):
    O=o[:,sl,:,1];X=c[:,sl,:,1]; new=sum((X[i]!=X[i-1]).any() for i in range(1,len(X))); no=sum((O[i]!=O[i-1]).any() for i in range(1,len(O))); e=[]
    for i in range(1,len(O)):
        if not (O[i]!=O[i-1]).any(): continue
        q=np.where((tc>to[i]-.15)&(tc<to[i]+.08))[0]
        if len(q): e.append(min(float((np.abs(O[i]-X[j])>12).mean()) for j in q))
    e=np.array(e or [0]); print(' ',n,'pictures/s original %.0f new %.0f'%(no/sec,new/sec),'| steps of the original found: pixels unlike, median %.3f%% p95 %.2f%%'%(100*np.median(e),100*np.percentile(e,95)))
